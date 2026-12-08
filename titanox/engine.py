"""Decision release, four-state verification, and inspectable evidence roles."""
from __future__ import annotations

from collections import defaultdict

from .logic import Syntax, canon, evaluate, parse_statement

ENGINE = "titanox-local/1"


def scan(regions,annotations):
    by_version=defaultdict(list)
    candidates=[]
    for row in regions:
        loc=row["id"]
        role=row["role"]
        st=row["statement"] or row["text"]
        formal=bool(row["statement"] or st.lstrip().upper().startswith(("FACT ","RULE ")))
        if role=="policy" and row["text"].strip():
            by_version[row["version_id"]].append(loc)
        if not formal:
            continue
        c={"ref":loc,"version":row["version_id"],"digest":row["digest"],"role":role,
           "region":loc,"basis":"formal_source","status":"candidate"}
        try:
            c["parsed"]=parse_statement(st)
            if row["quality"]=="review":
                c["status"]="needs_review"
            elif (role=="policy")!=(c["parsed"]["kind"]=="rule"):
                c["status"]="role_mismatch"
            else:
                c["status"]="grounded"
        except Syntax:
            c["status"]="unsupported_syntax"
        candidates.append(c)
    by_id={r["id"]:r for r in regions}
    for item in annotations:
        row=by_id.get(item["region_id"])
        if row is None:
            continue
        c={"ref":item["id"],"version":row["version_id"],"digest":row["digest"],
           "region":row["id"],"role":row["role"],"basis":"human_attested","status":"candidate"}
        if item["statement"]=="REVIEWED_NONMATERIAL" and item["quote"]==row["text"] and row["role"]!="outcome":
            c["status"]="reviewed_nonmaterial"
            candidates.append(c)
            continue
        try:
            p=parse_statement(item["statement"])
            c["parsed"]=p
            if (row["role"]=="policy")!=(p["kind"]=="rule"):
                c["status"]="role_mismatch"
            elif item["quote"] and item["quote"] in row["text"]:
                c["status"]="grounded"
            else:
                c["status"]="quote_no_longer_matches"
        except Syntax:
            c["status"]="unsupported_syntax"
        candidates.append(c)
    return candidates,by_version


def resolve_fact(rows,k,use):
    # Candidate opposition is recorded and blocks release instead of being ignored.
    found=[r for r in rows if r.get("parsed",{}).get("key")==k and r["parsed"]["kind"]=="fact"]
    ground=[r for r in found if r["status"]=="grounded"]
    pending=[r for r in found if r["status"]!="grounded"]
    seen=set()
    vals={}
    refs=[]
    for r in ground:
        v=r["parsed"]["value"]
        z=canon(v)
        marker=(r["digest"],z)
        refs.append(r["ref"])
        if marker in seen:
            use(r,"duplicate_evidence")
        else:
            use(r,"fact_support")
            seen.add(marker)
        vals[z]=v
    if len(vals)>1:
        for r in ground:
            use(r,"opposing_evidence")
        return {"status":"conflict","reason":"incompatible_grounded_values","refs":refs}
    for r in pending:
        use(r,"unconfirmed_candidate")
    if any(canon(r["parsed"]["value"]) not in vals for r in pending):
        return {"status":"unknown","reason":"unconfirmed_material_candidate",
                "refs":refs+[r["ref"] for r in pending]}
    if not vals:
        return {"status":"unknown","reason":"missing_grounded_fact","refs":refs}
    return {"status":"supported","reason":"one_supported_value","value":next(iter(vals.values())),"refs":refs}


def decide(versions,regions,annotations,mode,fact_key,requested_rules):
    candidates,policy_regions=scan(regions,annotations)
    available=[v["id"] for v in versions]
    # Every selected source is considered. Include role on consulted entries only.
    uses={}
    def use(r,role):
        uses.setdefault(r["ref"],{"ref":r["ref"],"version":r["version"],"region":r["region"],
                                  "basis":r["basis"],"roles":[]})
        if role not in uses[r["ref"]]["roles"]:
            uses[r["ref"]]["roles"].append(role)

    fact_rows=[c for c in candidates if c["role"]=="evidence"]
    obligations={}
    def resolve(k):
        if k not in obligations:
            obligations[k]=resolve_fact(fact_rows,k,use)
        return obligations[k]

    def result(disposition,checks,issues,proof_refs=()):
        for c in candidates:
            if c["ref"] not in uses:
                reason=("outside_decision_role" if c["role"]=="outcome" else
                        ("not_material" if c["status"]=="grounded" else c["status"]))
                use(c,reason)
        sanitized={k:{f:v for f,v in item.items() if f!="value"} for k,item in obligations.items()}
        return {"engine":ENGINE,"disposition":disposition,"checks":checks,
                "obligations":sanitized,"issues":issues,"source_versions":available,
                "opposition_search":{"strategy":"exhaustive_formal_and_attested_candidates",
                                     "regions_reviewed":len(regions),
                                     "candidate_count":len(candidates),
                                     "limitations":["unstructured_text_requires_review",
                                                    "sources_not_independently_authenticated"]},
                "evidence_uses":list(uses.values()),"proof_refs":list(proof_refs),
                "advisory_only":True,"calibrated_probability":None}

    covered={c["region"] for c in candidates if c["status"] in {"grounded","reviewed_nonmaterial"}}
    unreviewed_evidence=[r for r in regions if r["role"]=="evidence" and r["quality"]!="schema" and r["id"] not in covered]
    unreviewed_policy=[r for r in regions if r["role"]=="policy" and r["quality"]!="schema" and r["id"] not in covered]
    for r in unreviewed_evidence+unreviewed_policy:
        use({"ref":r["id"],"version":r["version_id"],"region":r["id"],"basis":"unreviewed_source"},
            "requires_materiality_review")
    if mode=="fact":
        if not fact_key:
            return result("NEEDS_CLARIFICATION",[],["choose_a_fact_key"])
        ob=resolve(fact_key)
        d={"supported":"GROUNDED_ANSWER","unknown":"NEEDS_EVIDENCE","conflict":"CONFLICT"}[ob["status"]]
        if unreviewed_evidence and d!="CONFLICT":
            return result("NEEDS_EVIDENCE",[],["selected_evidence_has_unreviewed_regions"],ob["refs"])
        return result(d,[],[] if d=="GROUNDED_ANSWER" else [ob["reason"]],ob["refs"])

    policies=[c for c in candidates if c["role"]=="policy"]
    grounded=[c for c in policies if c["status"]=="grounded"]
    by_rule=defaultdict(list)
    for c in grounded:
        by_rule[c["parsed"]["id"]].append(c)
    wanted=sorted(set(requested_rules) or set(by_rule))
    issues=[]
    checks=[]
    if unreviewed_evidence:
        issues.append("selected_evidence_has_unreviewed_regions")
    if unreviewed_policy:
        issues.append("selected_policy_has_unformalized_regions")
    unreadable_policy=set(v["id"] for v in versions if v["role"]=="policy" and v["id"] not in policy_regions)
    if unreadable_policy:
        issues.append("empty_policy")
    if not wanted:
        return result("NEEDS_CLARIFICATION",checks,issues+["no_grounded_rule_available"])
    for rid in wanted:
        found=by_rule[rid]
        if not found:
            checks.append({"id":rid,"status":"indeterminate","reason":"rule_not_grounded","refs":[]})
            continue
        defs={canon(r["parsed"]) for r in found}
        refs=[r["ref"] for r in found]
        for r in found:
            use(r,"policy_rule")
        if len(defs)>1:
            for r in found:
                use(r,"competing_rule")
            checks.append({"id":rid,"status":"conflicting","reason":"multiple_rule_definitions","refs":refs})
            continue
        pending=[r for r in policies if r["status"]!="grounded" and r.get("parsed",{}).get("id")==rid]
        if any(canon(r["parsed"]) not in defs for r in pending):
            for r in pending:
                use(r,"unconfirmed_policy_candidate")
            checks.append({"id":rid,"status":"indeterminate","reason":"unconfirmed_rule_definition","refs":refs})
            continue
        rule=found[0]["parsed"]
        cond=evaluate(rule["condition"],resolve)
        ex=evaluate(rule["exception"],resolve,"exception") if rule["exception"] is not None else None
        if ex and ex["status"]=="true":
            st,reason="not_applicable","grounded_exception_applies"
        elif cond["status"]=="conflict" or (ex and ex["status"]=="conflict"):
            st,reason="conflicting","material_conflict"
        elif (ex and ex["status"]=="unknown") or cond["status"]=="unknown":
            st,reason="indeterminate","proof_obligation_unresolved"
        elif cond["status"]=="true":
            st,reason="satisfied","rule_comparison_passed"
        else:
            st,reason="violated","rule_comparison_failed"
        checks.append({"id":rid,"status":st,"reason":reason,"refs":refs,"condition":cond,"exception":ex})
    statuses={c["status"] for c in checks}
    if "conflicting" in statuses:
        disposition="CONFLICT"
    elif issues or "indeterminate" in statuses:
        disposition="NEEDS_EVIDENCE"
    elif "violated" in statuses:
        disposition="VIOLATES_RULES"
    elif "satisfied" in statuses:
        disposition="SATISFIES_RULES"
    else:
        disposition="ABSTAIN"
        issues.append("no_applicable_rules")
    return result(disposition,checks,issues)
