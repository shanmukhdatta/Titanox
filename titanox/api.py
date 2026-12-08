"""Loopback-only local API. All substantive results are emitted after commit."""
from __future__ import annotations

import os
from pathlib import Path
import re
from typing import Annotated, Literal
from urllib.parse import quote

from fastapi import FastAPI, File, Form, Request, UploadFile
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse, PlainTextResponse, Response
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, ConfigDict, Field, StringConstraints

from . import service
from .demo import seed
from .extract import IntakeError, MAX_UPLOAD
from .logic import Syntax
from .store import Conflict, Missing, Store, ledger, require_ws

UI=Path(__file__).parent/"web"
MAX_BODY=MAX_UPLOAD+96*1024
HOST=re.compile(r"(?:localhost|127\.0\.0\.1|\[::1\])(?::\d{1,5})?\Z",re.I)
Slug=Annotated[str,StringConstraints(min_length=1,max_length=64,pattern=r"^[a-zA-Z][a-zA-Z0-9_-]*$")]
Id=Annotated[str,StringConstraints(min_length=32,max_length=32,pattern=r"^[a-f0-9]{32}$")]


class Model(BaseModel):
    model_config=ConfigDict(extra="forbid",str_strip_whitespace=True)


class CreateWorkspace(Model):
    name: str=Field(min_length=1,max_length=80)


class Decide(Model):
    question: str=Field(min_length=1,max_length=1600)
    mode: Literal["policy","fact"]="policy"
    versions: list[Id]|None=Field(default=None,max_length=48)
    rules: list[Slug]=Field(default_factory=list,max_length=48)
    fact_key: str|None=Field(default=None,max_length=90)
    previous: Id|None=None
    expected_outcome: str|None=Field(default=None,max_length=500)
    outcome_key: str|None=Field(default=None,max_length=90)


class Annotate(Model):
    model_config=ConfigDict(extra="forbid",str_strip_whitespace=False)
    quote: str=Field(min_length=1,max_length=5500)
    statement: str=Field(default="",max_length=2500)
    nonmaterial: bool=False
    confirmed: Literal[True]


class Outcome(Model):
    versions: list[Id]|None=Field(default=None,max_length=48)


class Demo(Model):
    domain: Literal["capacity","calibration"]="capacity"
    variant: Literal["pass","fail","conflict","missing"]="pass"


def default_db():
    return Path(os.environ.get("TITANOX_DB",Path.home()/".titanox"/"workspace.sqlite3"))


def create_app(path=None,ollama_model=None):
    st=Store(path or default_db())
    app=FastAPI(title="Titanox local workspace",version="1.0.0",docs_url=None,redoc_url=None)
    app.state.store=st
    app.mount("/assets",StaticFiles(directory=UI),"assets")

    @app.middleware("http")
    async def local_only(req:Request,call_next):
        host=req.headers.get("host","")
        origin=req.headers.get("origin")
        if not HOST.fullmatch(host) or (origin is not None and origin!=f"http://{host}"):
            return JSONResponse({"detail":"Only the local Titanox origin is allowed."},status_code=403)
        if req.method in {"POST","PUT","PATCH","DELETE"}:
            if req.headers.get("x-titanox-request")!="1":
                return JSONResponse({"detail":"Missing local request marker."},status_code=403)
            if req.method!="DELETE" and "content-length" not in req.headers:
                return JSONResponse({"detail":"Content length required."},status_code=411)
            length=req.headers.get("content-length","0")
            if not length.isdecimal() or len(length)>10 or int(length)>MAX_BODY:
                return JSONResponse({"detail":"Request too large."},status_code=413)
        resp=await call_next(req)
        resp.headers.update({
            "Cache-Control":"no-store",
            "X-Content-Type-Options":"nosniff",
            "X-Frame-Options":"DENY",
            "Referrer-Policy":"no-referrer",
            "Content-Security-Policy":
                "default-src 'none'; script-src 'self'; style-src 'self'; connect-src 'self'; "
                "img-src 'self' data:; frame-ancestors 'none'; form-action 'self'; base-uri 'none'"
        })
        return resp

    @app.exception_handler(Missing)
    async def missing(_,e):
        return JSONResponse({"detail":str(e)},status_code=404)

    @app.exception_handler(Conflict)
    async def conflict(_,e):
        return JSONResponse({"detail":str(e)},status_code=409)

    @app.exception_handler(Syntax)
    @app.exception_handler(IntakeError)
    async def invalid(_,e):
        return JSONResponse({"detail":str(e)},status_code=422)

    @app.exception_handler(RequestValidationError)
    async def validation(_,e):
        return JSONResponse({"detail":" ".join(".".join(map(str,x["loc"]))+": "+x["msg"] for x in e.errors()[:4])},
                            status_code=422)

    @app.get("/")
    def index():
        return FileResponse(UI/"index.html")

    @app.get("/api/health")
    def health():
        return {"status":"ok","scope":"single_user_loopback","neural_suggestions":bool(ollama_model)}

    @app.get("/api/workspaces")
    def all_ws():
        with st.tx() as db:
            return [dict(x) for x in db.execute("SELECT * FROM workspace ORDER BY created DESC")]

    @app.post("/api/workspaces",status_code=201)
    def create_ws(p:CreateWorkspace):
        with st.tx(write=True) as db:
            return service.created_workspace(db,p.name)

    @app.get("/api/workspaces/{ws}")
    def get_ws(ws:Id):
        with st.tx() as db:
            return service.workspace_summary(db,ws)

    @app.post("/api/demo",status_code=201)
    def demo(p:Demo):
        result=seed(st,p.domain,p.variant)
        return {"workspace":result["workspace"],"decision_id":result["decision"]["id"],"expected":result["expected"]}

    @app.post("/api/workspaces/{ws}/sources",status_code=201)
    def upload(ws:Id,file:Annotated[UploadFile,File()],
               role:Annotated[Literal["evidence","policy","outcome"],Form()]="evidence",
               title:Annotated[str,Form(max_length=100)]="",
               replaces:Annotated[str,Form(max_length=32)]=""):
        try:
            if not file.filename:
                raise Syntax("Choose a named file.")
            raw=file.file.read(MAX_UPLOAD+1)
            return service.upload(st,ws,file.filename,title.strip(),role,raw,replaces or None)
        finally:
            file.file.close()

    @app.get("/api/workspaces/{ws}/versions/{vid}")
    def get_version(ws:Id,vid:Id):
        with st.tx() as db:
            return service.version_details(db,ws,vid)

    @app.get("/api/workspaces/{ws}/versions/{vid}/download")
    def raw_file(ws:Id,vid:Id):
        with st.tx() as db:
            info=service.describe_version(db,ws,vid)
            if info["purged"]:
                raise Missing("Source data was deleted.")
            raw=db.execute("SELECT content FROM version WHERE id=?",(vid,)).fetchone()[0]
            return Response(raw,media_type="application/octet-stream",
                            headers={"Content-Disposition":"attachment; filename*=UTF-8''"+quote(info["filename"],safe="")})

    @app.post("/api/workspaces/{ws}/versions/{vid}/regions/{rid}/annotation",status_code=201)
    def annotation(ws:Id,vid:Id,rid:Id,p:Annotate):
        with st.tx(write=True) as db:
            return service.annotate(db,ws,vid,rid,p.statement,p.quote,p.nonmaterial,p.confirmed)

    @app.post("/api/workspaces/{ws}/versions/{vid}/regions/{rid}/suggestions")
    def suggestions(ws:Id,vid:Id,rid:Id):
        if not ollama_model:
            raise Conflict("Local model suggestions are disabled. Start with --ollama-model to enable them.")
        from .neural import suggest
        with st.tx() as db:
            ver=service.describe_version(db,ws,vid)
            row=db.execute("SELECT text FROM region WHERE id=? AND version_id=?",(rid,vid)).fetchone()
            if row is None or ver["purged"]:
                raise Missing("Source region not found.")
        try:
            results=suggest(ollama_model,row["text"],ver["role"])
        except ValueError as e:
            raise Conflict(str(e)) from e
        return {"candidates":results,"persisted":False}

    @app.get("/api/workspaces/{ws}/sources/{sid}/deletion-impact")
    def impact(ws:Id,sid:Id):
        with st.tx() as db:
            return service.deletion_impacts(db,ws,sid)

    @app.delete("/api/workspaces/{ws}/sources/{sid}")
    def purge(ws:Id,sid:Id,confirm:bool=False):
        if not confirm:
            raise Conflict("Confirm deletion after inspecting the affected records.")
        with st.tx(write=True) as db:
            return service.purge(db,ws,sid)

    @app.post("/api/workspaces/{ws}/decisions",status_code=201)
    def run(ws:Id,p:Decide):
        with st.tx(write=True) as db:
            return service.make_decision(db,ws,p.model_dump())

    @app.get("/api/workspaces/{ws}/decisions/{rid}")
    def decision(ws:Id,rid:Id):
        with st.tx() as db:
            return service.decision_detail(db,ws,rid)

    @app.get("/api/workspaces/{ws}/decisions/{rid}/export")
    def export(ws:Id,rid:Id,format:Literal["json","md"]="json"):
        with st.tx() as db:
            d=service.decision_detail(db,ws,rid)
        headers={"Content-Disposition":f'attachment; filename="titanox-{rid}.{format}"'}
        return JSONResponse(d,headers=headers) if format=="json" else PlainTextResponse(service.report_markdown(d),headers=headers)

    @app.post("/api/workspaces/{ws}/decisions/{rid}/outcomes",status_code=201)
    def outcome(ws:Id,rid:Id,p:Outcome):
        with st.tx(write=True) as db:
            return service.record_outcome(db,ws,rid,p.versions)

    @app.get("/api/workspaces/{ws}/audit")
    def audit(ws:Id):
        with st.tx() as db:
            require_ws(db,ws)
            return ledger(db,ws)

    return app
