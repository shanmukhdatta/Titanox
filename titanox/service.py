"""Application operations, with transactional decision and audit persistence."""
from __future__ import annotations

import hashlib
import html
import json
from pathlib import Path
import re

from .engine import decide, scan, resolve_fact
from .extract import extract
from .logic import Syntax, canon, key, parse_statement, parse_literal, render_literal
from .store import (Conflict, Missing, add_event, deleted_gaps, deletion_impacts, id_, ledger,
                    load_material, now, require, require_version, require_ws, versions)

ROLES = {"evidence","policy","outcome"}


def created_workspace(db,name):
    w=id_()
    ts=now()
    db.execute("INSERT INTO workspace VALUES(?,?,?)",(w,name,ts))
    add_event(db,w,"workspace_created",{})
    return {"id":w,"name":name,"created":ts}


def safe_filename(name):
    name=Path(name.replace("\\","/")).name.strip()
    if not name or len(name)>200 or any(ord(c)<32 or 0xD800<=ord(c)<=0xDFFF for c in name):
        raise Syntax("Invalid source filename.")
    return name


def put_source(db,ws,name,title,role,raw,extracted,replaces=None):
    require_ws(db,ws)
    name=safe_filename(name)
    if role not in ROLES:
        raise Syntax("Choose evidence, policy, or outcome.")
    if replaces:
        source=require(db,"source",ws,replaces)
        if source["deleted"]:
            raise Conflict("A deleted source cannot be replaced.")
        if source["role"]!=role:
            raise Conflict("A new source version must keep the same source role.")
        sid=replaces
        rev=db.execute("SELECT MAX(rev)+1 FROM version WHERE source_id=?",(sid,)).fetchone()[0]
        if rev>30:
            raise Conflict("Source version limit reached; create a separate source.")
    else:
        total=db.execute("SELECT COUNT(*) FROM source WHERE workspace=? AND deleted IS NULL",(ws,)).fetchone()[0]
        if total>=80:
            raise Conflict("Workspace source limit reached; archive or delete unused sources.")
        sid,rev=id_(),1
        db.execute("INSERT INTO source VALUES(?,?,?,?,?,NULL)",(sid,ws,title or name,role,now()))
    used=db.execute("SELECT COALESCE(SUM(length(v.content)),0) FROM version v JOIN source s ON s.id=v.source_id "
                    "WHERE s.workspace=?",(ws,)).fetchone()[0]
    if used+len(raw)>128*1024*1024:
        raise Conflict("Workspace source storage limit (128 MiB) reached.")
    vid=id_()
    digest=hashlib.sha256(raw).hexdigest()
    db.execute("INSERT INTO version VALUES(?,?,?,?,?,?,?, ?,NULL)",
               (vid,sid,rev,name,digest,now(),canon(extracted["warnings"]),raw))
    db.executemany("INSERT INTO region VALUES(?,?,?,?,?,?,?,?)",
                   [(id_(),vid,i,r["locator"],r["text"],r["quality"],r["statement"],
                     canon(r["box"]) if r["box"] is not None else None)
                    for i,r in enumerate(extracted["regions"],1)])
    add_event(db,ws,"source_version_added",{"source":sid,"version":vid,"revision":rev,
              "role":role,"sha256":digest,"regions":len(extracted["regions"])})
    return describe_version(db,ws,vid)


def upload(store,ws,name,title,role,raw,replaces=None):
    name=safe_filename(name)
    with store.tx() as db:
        require_ws(db,ws)
        if replaces:
            require(db,"source",ws,replaces)
    extracted=extract(name,raw)
    with store.tx(write=True) as db:
        return put_source(db,ws,name,title,role,raw,extracted,replaces)


def describe_version(db,ws,vid):
    d=require_version(db,ws,vid)
    d.pop("workspace")
    d["warnings"]=json.loads(d["warnings"])
    return d


def version_details(db,ws,vid):
    v=describe_version(db,ws,vid)
    regs,anns=load_material(db,[v])
    cs,_=scan(regs,anns)
    by_reg={}
    for r in cs:
        by_reg.setdefault(r["region"],[]).append({k:r[k] for k in ("ref","basis","status")})
    v["regions"]=[]
    for r in regs:
        v["regions"].append({"id":r["id"],"locator":r["locator"],"text":r["text"],"quality":r["quality"],
            "statement":r["statement"],"box":json.loads(r["box"]) if r["box"] else None,
            "candidates":by_reg.get(r["id"],[])})
    return v


def workspace_summary(db,ws):
    w=dict(require_ws(db,ws))
    sources=[]
    for s in db.execute("SELECT * FROM source WHERE workspace=? ORDER BY created DESC",(ws,)):
        d={k:s[k] for k in ("id","title","role","created","deleted")}
        d["versions"]=[describe_version(db,ws,r["id"]) for r in db.execute(
            "SELECT id FROM version WHERE source_id=? ORDER BY rev DESC",(s["id"],))]
        sources.append(d)
    runs=[]
    for r in db.execute("SELECT id,created,payload,previous FROM decision WHERE workspace=? ORDER BY created DESC LIMIT 100",(ws,)):
        payload=json.loads(r["payload"])
        runs.append({"id":r["id"],"created":r["created"],"disposition":payload["disposition"],"previous":r["previous"]})
    w.update(sources=sources,decisions=runs)
    return w


def annotate(db,ws,vid,rid,statement,quote,nonmaterial,confirmed):
    ver=describe_version(db,ws,vid)
    if ver["purged"]:
        raise Conflict("Deleted source material cannot be reviewed.")
    if confirmed is not True:
        raise Syntax("Confirm that you inspected the entire source region.")
    region=db.execute("SELECT * FROM region WHERE id=? AND version_id=?",(rid,vid)).fetchone()
    if not region:
        raise Missing("Source region not found.")
    if not quote.strip() or quote not in region["text"]:
        raise Syntax("Use an exact nonempty quote from the recorded source region.")
    if nonmaterial:
        if ver["role"]=="outcome" or quote!=region["text"]:
            raise Syntax("Only select the entire region to mark it reviewed and nonmaterial.")
        statement="REVIEWED_NONMATERIAL"
    else:
        p=parse_statement(statement)
        if (ver["role"]=="policy")!=(p["kind"]=="rule"):
            raise Syntax("Rule mappings must be in a policy source; fact mappings must be in evidence or outcome sources.")
    previous=db.execute("SELECT * FROM annotation WHERE region_id=?",(rid,)).fetchall()
    if len(previous)>=12:
        raise Conflict("Region annotation limit reached. Replace the source to revise mappings.")
    if any(a["statement"]==statement and a["quote"]==quote for a in previous):
        raise Conflict("This source region is already annotated that way.")
    aid=id_()
    db.execute("INSERT INTO annotation VALUES(?,?,?,?,?)",(aid,rid,statement,quote,now()))
    add_event(db,ws,"region_reviewed",{"annotation":aid,"region":rid,"version":vid,
                                    "basis":"human_attestation","nonmaterial":nonmaterial})
    return {"id":aid,"region":rid,"type":"nonmaterial" if nonmaterial else "human_attested"}


def purge(db,ws,sid):
    s=require(db,"source",ws,sid)
    if s["deleted"]:
        raise Conflict("This source is already deleted.")
    impact=deletion_impacts(db,ws,sid)
    ts=now()
    db.execute("UPDATE source SET title='[deleted source]',deleted=? WHERE id=?",(ts,sid))
    db.execute("DELETE FROM region WHERE version_id IN (SELECT id FROM version WHERE source_id=?)",(sid,))
    db.execute("UPDATE version SET content=NULL,filename='[deleted]',purged=?,warnings='[]' WHERE source_id=?",(ts,sid))
    add_event(db,ws,"source_content_purged",{"source":sid,**impact})
    return impact


def make_decision(db,ws,data):
    require_ws(db,ws)
    prev=data.get("previous")
    if prev:
        require(db,"decision",ws,prev)
    selected=versions(db,ws,data.get("versions"))
    regs,anns=load_material(db,selected)
    data=dict(data)
    fact_key=key(data["fact_key"]) if data.get("fact_key") else None
    expected=data.pop("expected_outcome",None)
    expected_typed=parse_literal(expected) if expected else None
    outcome_key=key(data["outcome_key"]) if data.get("outcome_key") else None
    if (expected_typed is None)!=(outcome_key is None):
        raise Syntax("Supply both an expected outcome and its outcome field, or neither.")
    data["expected_outcome"]=expected_typed
    data["outcome_key"]=outcome_key
    payload=decide(selected,regs,anns,data["mode"],fact_key,[x.lower() for x in data["rules"]])
    payload["attempts"]=[{"sequence":1,"steps":["source_snapshot","candidate_validation","opposition_search",
                         "symbolic_evaluation","release_gate"],"result":payload["disposition"]}]
    identity=id_()
    db.execute("INSERT INTO decision VALUES(?,?,?,?,?,?)",(identity,ws,now(),canon(data),canon(payload),prev))
    add_event(db,ws,"decision_recorded",{"decision":identity,"previous":prev,"versions":payload["source_versions"],
               "disposition":payload["disposition"],"engine":payload["engine"],
               "decision_digest":hashlib.sha256(canon([data,payload]).encode()).hexdigest()})
    return decision_detail(db,ws,identity)


def citation(db,ws,ref):
    q=("SELECT r.id AS region,r.locator,r.text,r.quality,r.statement,r.box,a.quote,a.statement AS mapped_statement,"
       " v.id AS version,v.rev,v.filename,v.digest,s.role,s.title FROM region r "
       "LEFT JOIN annotation a ON a.region_id=r.id AND a.id=? "
       "JOIN version v ON v.id=r.version_id JOIN source s ON s.id=v.source_id "
       "WHERE s.workspace=? AND v.purged IS NULL AND (r.id=? OR a.id=?)")
    r=db.execute(q,(ref,ws,ref,ref)).fetchone()
    if not r:
        return {"ref":ref,"audit_gap":True}
    d=dict(r)
    d.update(ref=ref,audit_gap=False)
    if d["box"]:
        d["box"]=json.loads(d["box"])
    return d


def graph(payload,citations,rid):
    nodes=[]
    edges=[]
    def node(id,typ,label,**rest):
        nodes.append({"id":id,"type":typ,"label":label,**rest})
    def edge(src,dest,role):
        edges.append({"from":src,"to":dest,"role":role})
    decision="decision:"+rid
    node(decision,"decision",payload["disposition"])
    for vid in payload["source_versions"]:
        source="version:"+vid
        node(source,"source_version",vid[:10])
        edge(source,decision,"selected")
    index={u["ref"]:u for u in payload["evidence_uses"]}
    for ref,u in index.items():
        c=citations[ref]
        n="evidence:"+ref
        node(n,"evidence",c.get("locator","Evidence gap"),roles=u["roles"])
        edge("version:"+u["version"],n,"contains")
    for k,ob in payload["obligations"].items():
        n="fact:"+k
        node(n,"claim",k,status=ob["status"])
        edge(n,decision,"proof_obligation")
        for ref in ob["refs"]:
            if ref in index:
                role="opposes" if "opposing_evidence" in index[ref]["roles"] else "evidence_for"
                edge("evidence:"+ref,n,role)
    for c in payload["checks"]:
        n="rule:"+c["id"]
        node(n,"rule",c["id"],status=c["status"])
        edge(n,decision,"checked")
        for ref in c["refs"]:
            if ref in index:
                edge("evidence:"+ref,n,"policy_basis")
        def follow(p):
            if not p:
                return
            if "key" in p:
                edge("fact:"+p["key"],n,p["path"])
            for child in p.get("items",[]):
                follow(child)
        follow(c.get("condition"))
        follow(c.get("exception"))
    return {"nodes":nodes,"edges":edges}


def decision_detail(db,ws,rid):
    row=require(db,"decision",ws,rid)
    p=json.loads(row["payload"])
    req=json.loads(row["request"])
    cites={r["ref"]:citation(db,ws,r["ref"]) for r in p["evidence_uses"]}
    gaps=deleted_gaps(db,ws,p["source_versions"])
    frozen=p["disposition"]
    answer=None
    if frozen=="GROUNDED_ANSWER" and not gaps:
        for ref in p["proof_refs"]:
            if not cites[ref]["audit_gap"]:
                c=cites[ref]
                statement=c["mapped_statement"] or c["statement"] or c["text"]
                answer=render_literal(parse_statement(statement)["value"])
                break
    outcomes=[]
    for o in db.execute("SELECT * FROM outcome WHERE workspace=? AND decision_id=? ORDER BY created",(ws,rid)):
        out=json.loads(o["payload"])
        out.update(id=o["id"],created=o["created"])
        out["audit_gaps"]=deleted_gaps(db,ws,out["source_versions"])
        out["citations"]=[citation(db,ws,ref) for ref in out["refs"]]
        outcomes.append(out)
    return {**p,"id":rid,"created":row["created"],"previous":row["previous"],"request":req,
            "answer":answer,"citations":cites,"audit_gaps":gaps,"outcomes":outcomes,
            "sources":[describe_version(db,ws,v) for v in p["source_versions"]],
            "graph":graph(p,cites,rid),"historical_only":bool(gaps)}


def record_outcome(db,ws,rid,selection=None):
    row=require(db,"decision",ws,rid)
    req=json.loads(row["request"])
    field=req.get("outcome_key")
    if not field:
        raise Conflict("This decision did not record an expected outcome and field before verification.")
    # Examine every active outcome record for opposition; explicitly chosen historical
    # versions can add context but may not hide a newer contradictory result.
    active=[v for v in versions(db,ws) if v["role"]=="outcome"]
    if selection:
        extra=versions(db,ws,selection)
        if any(v["role"]!="outcome" for v in extra):
            raise Syntax("Only outcome-source versions can certify a result.")
        existing={v["id"] for v in active}
        active.extend(v for v in extra if v["id"] not in existing)
    regs,anns=load_material(db,active)
    cs,_=scan(regs,anns)
    fs=[r for r in cs if r["role"]=="outcome"]
    known=resolve_fact(fs,field,lambda *a:None)
    covered={c["region"] for c in fs if c["status"]=="grounded"}
    pre=[r["ref"] for r in fs if r["ref"] in known["refs"] and
         next(v["created"] for v in active if v["id"]==r["version"]) <= row["created"]]
    if known["status"]=="conflict":
        status="outcome_conflict"
    elif pre:
        status="not_prospective"
    elif any(r["quality"]!="schema" and r["id"] not in covered for r in regs):
        status="outcome_needs_review"
    elif known["status"]!="supported":
        status="outcome_unverified"
    else:
        status="matches" if canon(known["value"])==canon(req["expected_outcome"]) else "differs"
    oid=id_()
    out={"status":status,"field":field,"refs":known["refs"],"source_versions":[v["id"] for v in active],
         "relative_to_supplied_records":True,"learning_case":"candidate_for_review" if status=="differs" else None}
    db.execute("INSERT INTO outcome VALUES(?,?,?,?,?)",(oid,ws,rid,now(),canon(out)))
    add_event(db,ws,"outcome_checked",{"decision":rid,"outcome":oid,"status":status,
                                    "versions":out["source_versions"]})
    return {**out,"id":oid}


def report_markdown(d):
    def plain(value):
        value=html.escape(str(value),quote=False)
        value=" ".join(value.splitlines())
        return re.sub(r"([\\\x60*_{}\[\]()#+.!|~-])",r"\\\1",value)
    lines=["# Titanox decision record","",f"Record: {d['id']}",f"Recorded: {d['created']}",
           "Advisory only. Verification is relative to supplied evidence.",
           "",f"Disposition: **{d['disposition']}**","",plain(d["request"]["question"])]
    if d["answer"] is not None:
        lines += ["", "Grounded value: "+plain(d["answer"])]
    if d["audit_gaps"]:
        lines+=["","Historical result: source content was removed; cannot re-inspect all evidence."]
    lines+=["","## Rule checks",""]
    lines.extend(f"- {r['id']}: {r['status']} ({r['reason']})" for r in d["checks"])
    lines+=["","## Proof obligations",""]
    lines.extend(f"- {k}: {r['status']} ({r['reason']})" for k,r in d["obligations"].items())
    lines+=["","## Evidence roles",""]
    for u in d["evidence_uses"]:
        c=d["citations"][u["ref"]]
        lines.append(f"- {u['ref']}: {', '.join(u['roles'])} — {plain(c.get('locator','source evidence unavailable'))}")
    lines+=["","## Outcome checks",""]
    lines.extend(f"- {o['id']}: {o['status']}" for o in d["outcomes"])
    lines+=["","## Limitations","","No calibrated correctness probability. An unconfirmed interpretation cannot authorize an action.",""]
    return "\n".join(lines)
