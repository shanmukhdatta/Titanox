"""Workspace-keyed SQLite storage and a hash-linked operation ledger."""
from __future__ import annotations

from contextlib import contextmanager
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import sqlite3
from uuid import uuid4

from .logic import canon

DDL = """
CREATE TABLE IF NOT EXISTS workspace(id TEXT PRIMARY KEY, name TEXT NOT NULL, created TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS source(
 id TEXT PRIMARY KEY, workspace TEXT NOT NULL REFERENCES workspace(id),
 title TEXT NOT NULL, role TEXT NOT NULL, created TEXT NOT NULL, deleted TEXT);
CREATE TABLE IF NOT EXISTS version(
 id TEXT PRIMARY KEY, source_id TEXT NOT NULL REFERENCES source(id), rev INTEGER NOT NULL,
 filename TEXT NOT NULL, digest TEXT NOT NULL, created TEXT NOT NULL, warnings TEXT NOT NULL,
 content BLOB, purged TEXT, UNIQUE(source_id,rev));
CREATE TABLE IF NOT EXISTS region(
 id TEXT PRIMARY KEY, version_id TEXT NOT NULL REFERENCES version(id), ordinal INTEGER NOT NULL,
 locator TEXT NOT NULL, text TEXT NOT NULL, quality TEXT NOT NULL, statement TEXT, box TEXT);
CREATE TABLE IF NOT EXISTS annotation(
 id TEXT PRIMARY KEY, region_id TEXT NOT NULL REFERENCES region(id) ON DELETE CASCADE,
 statement TEXT NOT NULL, quote TEXT NOT NULL, created TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS decision(
 id TEXT PRIMARY KEY, workspace TEXT NOT NULL REFERENCES workspace(id), created TEXT NOT NULL,
 request TEXT NOT NULL, payload TEXT NOT NULL, previous TEXT REFERENCES decision(id));
CREATE TABLE IF NOT EXISTS outcome(
 id TEXT PRIMARY KEY, workspace TEXT NOT NULL REFERENCES workspace(id),
 decision_id TEXT NOT NULL REFERENCES decision(id), created TEXT NOT NULL, payload TEXT NOT NULL);
CREATE TABLE IF NOT EXISTS event(
 workspace TEXT NOT NULL REFERENCES workspace(id), seq INTEGER NOT NULL,
 kind TEXT NOT NULL, payload TEXT NOT NULL, created TEXT NOT NULL,
 prev TEXT NOT NULL, digest TEXT NOT NULL, PRIMARY KEY(workspace,seq));
CREATE INDEX IF NOT EXISTS ix_source ON source(workspace);
CREATE INDEX IF NOT EXISTS ix_version ON version(source_id);
CREATE INDEX IF NOT EXISTS ix_region ON region(version_id);
CREATE INDEX IF NOT EXISTS ix_annotation ON annotation(region_id);
CREATE INDEX IF NOT EXISTS ix_decision ON decision(workspace,created);
CREATE INDEX IF NOT EXISTS ix_outcome ON outcome(workspace,decision_id,created);
"""

VERSION_FIELDS = ("v.id, v.source_id, v.rev, v.filename, v.digest, v.created,"
                  "v.warnings, v.purged, s.title, s.role, s.deleted, s.workspace")


def id_():
    return uuid4().hex


def now():
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


class Missing(Exception):
    pass


class Conflict(Exception):
    pass


class Store:
    def __init__(self,path):
        self.path=Path(path).expanduser()
        self.path.parent.mkdir(parents=True,exist_ok=True,mode=0o700)
        try:
            fd=os.open(self.path,os.O_CREAT | os.O_EXCL | os.O_WRONLY,0o600)
        except FileExistsError:
            pass
        else:
            os.close(fd)
        with self.tx(write=True) as db:
            db.executescript(DDL)
            db.execute("PRAGMA user_version=1")

    @contextmanager
    def tx(self,write=False):
        db=sqlite3.connect(self.path,timeout=8,isolation_level=None)
        db.row_factory=sqlite3.Row
        try:
            db.execute("PRAGMA foreign_keys=ON")
            db.execute("PRAGMA secure_delete=ON")
            db.execute("BEGIN IMMEDIATE" if write else "BEGIN")
            yield db
            if db.in_transaction:
                db.execute("COMMIT")
        except BaseException:
            if db.in_transaction:
                db.execute("ROLLBACK")
            raise
        finally:
            db.close()


def require(db,table,ws,pid):
    assert table in {"source","decision","outcome"}
    row=db.execute(f"SELECT * FROM {table} WHERE id=? AND workspace=?",(pid,ws)).fetchone()
    if row is None:
        raise Missing(f"{table.capitalize()} not found in this workspace.")
    return row


def require_ws(db,ws):
    row=db.execute("SELECT * FROM workspace WHERE id=?",(ws,)).fetchone()
    if row is None:
        raise Missing("Workspace not found.")
    return row


def require_version(db,ws,vid):
    v=db.execute(f"SELECT {VERSION_FIELDS} FROM version v JOIN source s ON s.id=v.source_id "
                 "WHERE v.id=? AND s.workspace=?",(vid,ws)).fetchone()
    if v is None:
        raise Missing("Source version not found in this workspace.")
    return dict(v)


def versions(db,ws,selected=None):
    if selected is None:
        rows=db.execute(f"SELECT {VERSION_FIELDS} FROM version v JOIN source s ON s.id=v.source_id "
                        "WHERE s.workspace=? AND s.deleted IS NULL AND v.purged IS NULL AND "
                        "v.rev=(SELECT MAX(rev) FROM version WHERE source_id=s.id) ORDER BY v.created,v.id",(ws,))
        out=[dict(r) for r in rows]
    else:
        out=[require_version(db,ws,x) for x in dict.fromkeys(selected)]
        if any(v["purged"] for v in out):
            raise Conflict("A selected source version has been deleted. Choose an inspectable version.")
    if len(out)>48:
        raise Conflict("Select at most 48 source versions for a decision.")
    if len({v["source_id"] for v in out})!=len(out):
        raise Conflict("Select only one version per source.")
    return out


def load_material(db,selected):
    ids=[v["id"] for v in selected]
    if not ids:
        return [],[]
    marks=",".join("?" for _ in ids)
    regs=[dict(r) for r in db.execute(
         f"SELECT r.*, v.digest,s.role FROM region r JOIN version v ON v.id=r.version_id "
         f"JOIN source s ON s.id=v.source_id WHERE r.version_id IN ({marks}) ORDER BY r.version_id,r.ordinal LIMIT 4201",ids)]
    if len(regs)>4200 or sum(len(r['text']) for r in regs)>2_500_000:
        raise Conflict("Selected sources exceed the combined region limit; select fewer files.")
    anns=[dict(r) for r in db.execute(
         f"SELECT a.* FROM annotation a JOIN region r ON r.id=a.region_id "
         f"WHERE r.version_id IN ({marks}) ORDER BY a.created,a.id LIMIT 8001", ids)]
    if len(anns)>8000:
        raise Conflict("Selected annotations exceed the combined limit.")
    return regs,anns


def digest_event(ws,seq,kind,payload,created,prior):
    return hashlib.sha256(canon([ws,seq,kind,json.loads(payload),created,prior]).encode()).hexdigest()


def add_event(db,ws,kind,payload):
    row=db.execute("SELECT seq,digest FROM event WHERE workspace=? ORDER BY seq DESC LIMIT 1",(ws,)).fetchone()
    seq,prev=(row["seq"]+1,row["digest"]) if row else (1,"")
    ts=now()
    p=canon(payload)
    h=digest_event(ws,seq,kind,p,ts,prev)
    db.execute("INSERT INTO event VALUES(?,?,?,?,?,?,?)",(ws,seq,kind,p,ts,prev,h))
    return seq,h


def ledger(db,ws):
    out=[]; prior=""; chain=True; recorded={}
    for i,r in enumerate(db.execute("SELECT * FROM event WHERE workspace=? ORDER BY seq",(ws,)),1):
        d=dict(r)
        chain=chain and i==d["seq"] and prior==d["prev"] and d["digest"]==digest_event(
            ws,d["seq"],d["kind"],d["payload"],d["created"],d["prev"])
        prior=d["digest"]
        d["payload"]=json.loads(d["payload"])
        if d["kind"]=="decision_recorded":
            recorded[d["payload"]["decision"]]=d["payload"]["decision_digest"]
        out.append(d)
    actual={r["id"]:hashlib.sha256(canon([json.loads(r["request"]),json.loads(r["payload"])]).encode()).hexdigest()
            for r in db.execute("SELECT id,request,payload FROM decision WHERE workspace=?",(ws,))}
    decisions_match=actual==recorded
    return {"valid":chain and decisions_match,"event_chain_valid":chain,"decision_hashes_valid":decisions_match,
            "events":out,"limitation":"Local hash consistency only; not externally anchored or tamper-proof."}


def deleted_gaps(db,ws,vids):
    gaps=[]
    for vid in vids:
        v=require_version(db,ws,vid)
        if v["purged"]:
            gaps.append({"version":vid,"reason":"source_content_purged","deleted_at":v["purged"]})
    return gaps


def deletion_impacts(db,ws,sid):
    require(db,"source",ws,sid)
    vids=[r["id"] for r in db.execute("SELECT id FROM version WHERE source_id=? ORDER BY rev",(sid,))]
    vset=set(vids)
    result=[]
    for r in db.execute("SELECT id,payload FROM decision WHERE workspace=?",(ws,)):
        if vset.intersection(json.loads(r["payload"])["source_versions"]):
            result.append(r["id"])
    affected_outcomes=[]
    for r in db.execute("SELECT id,payload FROM outcome WHERE workspace=?",(ws,)):
        if vset.intersection(json.loads(r["payload"]).get("source_versions",[])):
            affected_outcomes.append(r["id"])
    return {"versions":vids,"affected_decisions":result,"affected_outcomes":affected_outcomes}
