"use strict";
const byId = id => document.getElementById(id);
const list = byId("workspaces"), dialog = byId("dialog"), body = byId("dialog-body");
const state = {ws:null, summary:null, selected:new Map(), shown:null, previous:null, neural:false};
const disposition = {
  SATISFIES_RULES:"Selected rules satisfied", VIOLATES_RULES:"Selected rule violated",
  CONFLICT:"Conflicting evidence", NEEDS_EVIDENCE:"More evidence or review needed",
  NEEDS_CLARIFICATION:"Clarification needed", ABSTAIN:"No applicable conclusion", GROUNDED_ANSWER:"Grounded fact"
};
const issue = {
  selected_policy_has_unformalized_regions:"Selected policy text still needs a rule mapping or a nonmaterial review.",
  selected_evidence_has_unreviewed_regions:"Some selected evidence still needs review for relevant or opposing facts.",
  missing_grounded_fact:"No grounded value for a required field was found.",
  unconfirmed_material_candidate:"A potentially material candidate has not been confirmed.",
  no_grounded_rule_available:"Add or confirm a rule from a policy source, or choose fact lookup.",
  choose_a_fact_key:"Choose a fact key such as case.hours.",
  no_applicable_rules:"All checked rules were excluded by their recorded exceptions."
};
const toWords = x => String(x).replaceAll("_"," ");
const appPath = (suffix, ws=state.ws) => "/api/workspaces/"+encodeURIComponent(ws)+suffix;
const el = (tag,text,cls) => {
  const x=document.createElement(tag);
  if (text !== undefined && text !== null) x.textContent=String(text);
  if (cls) x.className=cls;
  return x;
};
const pill = text => el("span",toWords(text),"pill");
const button = (text, fn, cls) => {
  const x=el("button",text,cls); x.type="button"; x.addEventListener("click",fn); return x;
};
const link = (text, href, cls) => {const x=el("a",text,cls);x.href=href;return x;};
function tell(text,error=false) {
  const m=dialog.open?byId("dialog-notice"):byId("message");
  m.hidden=!text;m.textContent=text||"";m.classList.toggle("error",error);
}
function setBusy(b,work) {
  if (b.disabled) return;
  b.disabled=true;
  tell("");
  return Promise.resolve().then(work).catch(e=>tell(e.message,true)).finally(()=>b.disabled=false);
}
async function api(path, opts={}) {
  let headers={};
  const method=opts.method||"GET", data=opts.body;
  if (method!=="GET") headers["X-Titanox-Request"]="1";
  if (data!==undefined && !(data instanceof FormData)) {
    headers["Content-Type"]="application/json";
  }
  let response;
  try {
    response=await fetch(path,{method,headers,body:data===undefined||data instanceof FormData?data:JSON.stringify(data)});
  } catch {
    throw new Error("Can’t reach the local Titanox server.");
  }
  if (!response.ok) {
    let message="Request failed ("+response.status+").";
    try { const payload=await response.json(); if (typeof payload.detail==="string") message=payload.detail; }
    catch { /* Keep the visible status instead of displaying untrusted response HTML. */ }
    throw new Error(message);
  }
  return response.json();
}
function open(title,content) {
  byId("dialog-title").textContent=title; body.replaceChildren(content);
  byId("dialog-notice").hidden=true;
  if(!dialog.open) dialog.showModal();
}
function appendField(parent,label,id,tag="input",value="",options={}) {
  const l=el("label",label);l.htmlFor=id;
  const input=el(tag);input.id=id;input.name=id;
  Object.assign(input,options); if(value) input.value=value;
  parent.append(l,input); return input;
}
function makeSelect(values, id) {
  const s=el("select"); if(id)s.id=id;
  for(const [v,l] of values) { const o=el("option",l);o.value=v;s.append(o); }
  return s;
}
async function listWs(preferred) {
  const records=await api("/api/workspaces");
  list.replaceChildren(el("option","Choose a workspace"));
  list.options[0].value="";
  for(const w of records){const o=el("option",w.name);o.value=w.id;list.append(o);}
  if(preferred && records.some(x=>x.id===preferred)){list.value=preferred;await choose(preferred);}
}
async function choose(ws) {
  state.ws=ws||null;state.selected=new Map();state.summary=null;state.shown=null;state.previous=null;
  clearQuestion();
  byId("result").replaceChildren();
  byId("work").hidden=!ws;
  byId("welcome").hidden=!!ws;
  byId("sidebar-work").hidden=!ws;
  if (ws) {
    localStorage.setItem("titanox.workspace",ws);
    const summary=await api(appPath("",ws));
    if(state.ws!==ws) return;
    state.summary=summary;
    for(const s of summary.sources) if(!s.deleted && s.versions.length) state.selected.set(s.id,s.versions[0].id);
    drawWorkspace();
  } else {
    localStorage.removeItem("titanox.workspace");
    byId("workspace-summary").replaceChildren(el("p","Create a private workspace or load a fictional example.","muted tiny"));
  }
}
async function refresh() {
  const ws=state.ws;
  const data=await api(appPath("",ws));
  if(state.ws===ws){state.summary=data;drawWorkspace();}
}
function drawWorkspace(){
  const w=state.summary; if(!w || w.id!==state.ws)return;
  byId("workspace-name").textContent=w.name;
  byId("workspace-summary").replaceChildren(el("p","Advisory only · Saved locally","muted tiny"));
  const cards=byId("sources"); cards.replaceChildren();
  for (const s of w.sources) {
    if (s.deleted) continue;
    const row=el("div",null,"source-item"), mark=el("input"), content=el("div");
    const selected=state.selected.get(s.id), v=s.versions.find(x=>x.id===selected)||s.versions[0];
    mark.type="checkbox";mark.setAttribute("aria-label","Include "+s.title);mark.checked=!!selected;
    const picker=makeSelect(s.versions.filter(x=>!x.purged).map(x=>[x.id,"v"+x.rev+" · "+x.filename]));
    picker.setAttribute("aria-label","Source version for "+s.title);picker.value=v.id;
    mark.addEventListener("change",()=>{if(mark.checked)state.selected.set(s.id,picker.value);else state.selected.delete(s.id);drawSelection();});
    picker.addEventListener("change",()=>{if(mark.checked)state.selected.set(s.id,picker.value);drawSelection();});
    const b=el("div",null,"source-buttons");
    const view=button("Inspect",()=>setBusy(view,async()=>inspect(picker.value)));
    const replace=button("Replace",()=>uploadForm(s));
    const del=button("Delete",()=>setBusy(del,async()=>showDeletion(s)));
    b.append(view,replace,del);
    content.append(el("strong",s.title),el("div",toWords(s.role),"muted tiny"),picker,b);row.append(mark,content);cards.append(row);
  }
  if(!cards.children.length)cards.append(el("p","No active sources yet.","muted tiny"));
  const history=byId("history");history.replaceChildren();
  for(const r of w.decisions) {
    const b=button("",()=>setBusy(b,async()=>showDecision(r.id)),"history-item");
    b.append(el("span",disposition[r.disposition]||toWords(r.disposition)),
             el("time",new Date(r.created).toLocaleDateString(undefined,{month:"short",day:"numeric"}),"muted"));
    history.append(b);
  }
  if(!history.children.length)history.append(el("p","No decision records yet.","muted tiny"));
  drawSelection();
}
function drawSelection() {
  const n=state.selected.size;
  byId("selection-count").textContent=n+" source version"+(n===1?"":"s")+" selected"+(state.previous?" · continuing "+state.previous.slice(0,8):"");
}
function clearQuestion(){
  byId("decision-form").reset();state.previous=null;byId("forecast").open=false;
  updateMode();drawSelection();
}
function updateMode(){
  const fact=byId("mode").value==="fact";
  byId("rule-fields").hidden=fact;byId("fact-fields").hidden=!fact;
}
function newWorkspace(){
  const f=el("form");
  const name=appendField(f,"Workspace name","new-name","input","",{required:true,maxLength:80});
  const actions=el("div",null,"action-row");
  const submit=el("button","Create workspace","primary");submit.type="submit";
  const demo=button("View fictional examples",async()=>{dialog.close();list.value="";await choose("");});
  actions.append(submit,demo); f.append(actions);
  f.addEventListener("submit",e=>{e.preventDefault();setBusy(submit,async()=>{
    const w=await api("/api/workspaces",{method:"POST",body:{name:name.value}});
    dialog.close();await listWs(w.id);tell("Workspace created.");
  });});
  open("New workspace",f);
}
function uploadForm(source) {
  const f=el("form"), ws=state.ws;
  if(source) f.append(el("p","Earlier decisions keep their original versions.","muted"));
  const file=appendField(f,"Source file","file","input","",{type:"file",required:true,accept:".pdf,.docx,.csv,.xlsx,.png,.jpg,.jpeg,.txt,.md"});
  const title=appendField(f,"Display name (optional)","title","input","",{maxLength:100});
  const l=el("label","Source role");l.htmlFor="role";
  const role=makeSelect([["evidence","Evidence / case record"],["policy","Policy / decision rules"],["outcome","Outcome / later result"]],"role");
  if(source){role.value=source.role;role.disabled=true;}
  f.append(l,role,el("p","Local parsing only. Up to 8 MiB per file. OCR material must be reviewed.","muted tiny"));
  const actions=el("div",null,"action-row"), submit=el("button",source?"Save new version":"Import source","primary");
  submit.type="submit";actions.append(submit);f.append(actions);
  f.addEventListener("submit",e=>{e.preventDefault();setBusy(submit,async()=>{
    const d=new FormData();d.append("file",file.files[0]);d.append("title",title.value);d.append("role",role.value);
    if(source)d.append("replaces",source.id);
    const v=await api(appPath("/sources",ws),{method:"POST",body:d});
    if(state.ws!==ws)return;
    state.selected.set(v.source_id,v.id);dialog.close();await refresh();tell("Source version saved.");
  });});
  open(source?"Replace "+source.title:"Import a source",f);
}
async function showDeletion(source){
  const ws=state.ws;
  const t=await api(appPath("/sources/"+source.id+"/deletion-impact",ws));
  const pane=el("div");
  pane.append(el("p","Delete all "+t.versions.length+" versions of this source? This will remove the original bytes, extracted text, and source annotations."),
              el("p",t.affected_decisions.length+" decision(s) and "+t.affected_outcomes.length+" outcome check(s) will show an evidence gap. Previously downloaded reports are not recalled.","muted"));
  const confirm=button("Delete source content",()=>setBusy(confirm,async()=>{
    await api(appPath("/sources/"+source.id+"?confirm=true",ws),{method:"DELETE"});
    if(state.ws!==ws)return;
    state.selected.delete(source.id);dialog.close();await refresh();
    if(state.shown)await showDecision(state.shown.id);
    tell("Source deleted. Existing audit records were not rewritten.");
  }));
  pane.append(confirm);open("Delete "+source.title,pane);
}
async function inspect(vid,selectedRegion){
  const ws=state.ws;
  const d=await api(appPath("/versions/"+vid,ws));
  if(state.ws!==ws)return;
  const pane=el("div");
  pane.append(el("p",toWords(d.role)+" · Source version "+d.rev,"muted"),el("p","SHA‑256: "+d.digest,"wrap tiny muted"));
  if(d.purged){pane.append(el("p","This source has been deleted and its evidence can no longer be inspected."));open("Source version",pane);return;}
  pane.append(link("Download original",appPath("/versions/"+vid+"/download",ws),"download"));
  for(const w of d.warnings)pane.append(el("p",w,"notice"));
  const filter=appendField(pane,"Filter regions","filter-regions","input","",{placeholder:"Find a phrase or locator"});
  const regions=el("div");pane.append(regions);
  let page=0;
  function renderRegions(){
    regions.replaceChildren();
    const q=filter.value.toLowerCase(), records=d.regions.filter(r=>!q||(r.locator+" "+r.text).toLowerCase().includes(q));
    const start=page*20;
    for(const r of records.slice(start,start+20)) {
      const card=el("div",null,"region");card.id="region-"+r.id;
      const line=el("strong",r.locator);
      card.append(line,pill(r.quality),el("pre",r.text));
      if(r.box)card.append(el("div","OCR bounds (left, top, right, bottom): "+r.box.join(", "),"muted tiny"));
      if(r.statement)card.append(el("code",r.statement));
      for(const c of r.candidates)card.append(pill(c.status+" · "+c.basis));
      const actions=el("div",null,"action-row");
      actions.append(button("Review / map",()=>review(d,r)));
      if(state.neural){
        const s=button("Suggest with local model",()=>setBusy(s,async()=>{
          const payload=await api(appPath("/versions/"+vid+"/regions/"+r.id+"/suggestions",ws),{method:"POST",body:{}});
          if (!payload.candidates.length) {tell("No grounded candidate was proposed by the local model.");return;}
          review(d,r,payload.candidates);
        }));
        actions.append(s);
      }
      card.append(actions);regions.append(card);
    }
    if(records.length>20){
      const p=el("div",null,"action-row");
      const back=button("Previous",()=>{page--;renderRegions();}),next=button("Next",()=>{page++;renderRegions();});
      back.disabled=page===0;next.disabled=start+20>=records.length;
      p.append(back,el("span",(start+1)+"–"+Math.min(start+20,records.length)+" of "+records.length,"muted tiny"),next);regions.append(p);
    }
  }
  if(selectedRegion){const idx=d.regions.findIndex(r=>r.id===selectedRegion);if(idx>=0)page=Math.floor(idx/20);}
  filter.addEventListener("input",()=>{page=0;renderRegions();});
  renderRegions();open(d.title,pane);
  if(selectedRegion)byId("region-"+selectedRegion)?.scrollIntoView({block:"nearest"});
}
function review(d,r,suggestions=[]){
  const ws=state.ws,f=el("form");
  f.append(el("p",r.locator,"muted tiny"),el("pre",r.text,"wrap"));
  const center=el("div");
  const quote=appendField(f,"Exact evidence quote","quote","textarea",r.text,{rows:3,required:true,maxLength:5500});
  const statement=appendField(f,"Typed fact or rule","statement","textarea",r.statement||(r.text.match(/^\s*(FACT|RULE)\s/i)?r.text:""),
                             {rows:2,maxLength:2500,placeholder:"FACT case.hours = 93 h"});
  if(suggestions.length){
    center.append(el("p","Unverified model candidates. Select one to inspect and edit."));
    for(const s of suggestions)center.append(button(s.statement,()=>{quote.value=s.quote;statement.value=s.statement;},"small"));
    f.prepend(center);
  }
  const nm=el("input");nm.type="checkbox";nm.id="nonmaterial";
  const a=el("label","Mark the full region reviewed and nonmaterial");a.prepend(nm);
  nm.addEventListener("change",()=>{if(nm.checked)quote.value=r.text;statement.disabled=nm.checked;});
  if(d.role!=="outcome")f.append(a);
  const ok=el("input");ok.type="checkbox";ok.required=true;
  const confirm=el("label","I checked the entire source region and verified the mapping or nonmaterial status.");confirm.prepend(ok);f.append(confirm);
  const actions=el("div",null,"action-row"),submit=el("button","Save review","primary");submit.type="submit";
  actions.append(submit,button("Back",()=>inspect(d.id,r.id).catch(e=>tell(e.message,true))));f.append(actions);
  f.addEventListener("submit",e=>{e.preventDefault();setBusy(submit,async()=>{
    await api(appPath("/versions/"+d.id+"/regions/"+r.id+"/annotation",ws),
      {method:"POST",body:{quote:quote.value,statement:statement.value,nonmaterial:nm.checked,confirmed:ok.checked}});
    await inspect(d.id,r.id);tell("Review recorded. Run a new decision to use it.");
  });});
  open("Review source region",f);
}
function tree(proof){
  const node=el("li");
  node.append(el("strong",proof.key||proof.op),pill(proof.status));
  if(proof.reason)node.append(el("span"," "+toWords(proof.reason),"muted tiny"));
  if(proof.items){const nested=el("ul",null,"proof-tree");for(const x of proof.items)nested.append(tree(x));node.append(nested);}
  return node;
}
function section(title,openDefault=false){
  const details=el("details"),s=el("summary",title);details.open=openDefault;details.append(s);return details;
}
async function showDecision(id){
  const ws=state.ws, d=await api(appPath("/decisions/"+id,ws));
  if(ws!==state.ws)return;
  state.shown=d;drawDecision(d);
}
function drawDecision(d){
  const card=el("article",null,"panel result-card");
  let cls=["SATISFIES_RULES","GROUNDED_ANSWER"].includes(d.disposition)?"good":
     ["VIOLATES_RULES","CONFLICT"].includes(d.disposition)?"bad":"";
  const head=el("div",null,"result-head");
  head.append(el("span",disposition[d.disposition]||toWords(d.disposition),"status "+cls),
    el("span",new Date(d.created).toLocaleString(),"muted tiny"));
  card.append(head,el("h3",d.request.question));
  if(d.answer!==null)card.append(el("p",d.answer,"answer"));
  if(d.historical_only)card.append(el("p","Historical result only. One or more source versions were deleted and can no longer be checked.","notice"));
  card.append(el("p","Advisory · Relative to selected source material · No calibrated correctness percentage","muted tiny"));
  for(const text of d.issues)card.append(el("p",issue[text]||toWords(text),"notice"));
  const proof=section("Rule checks and proof obligations",true);
  for(const c of d.checks){
    const item=el("div",null,"proof-row");
    item.append(el("strong",c.id),pill(c.status),el("span",toWords(c.reason),"tiny muted"));
    if(c.condition||c.exception){const ul=el("ul",null,"proof-tree");if(c.condition)ul.append(tree(c.condition));if(c.exception){ul.append(el("li","Exception"));ul.append(tree(c.exception));}item.append(ul);}
    proof.append(item);
  }
  for(const [k,ob] of Object.entries(d.obligations))proof.append(el("div",k+" · "+toWords(ob.status)+" · "+toWords(ob.reason),"proof-row tiny"));
  if(!d.checks.length&&!Object.keys(d.obligations).length)proof.append(el("p","No grounded check could run.","muted tiny"));
  card.append(proof);
  const evidence=section("Evidence and citations ("+d.evidence_uses.length+")",true);
  evidence.append(el("p",d.opposition_search.regions_reviewed+" regions searched for formal statements, opposing facts, and review gaps.","muted tiny"));
  let index=0;
  const cites=el("div"),more=button("Show more sources",()=>loadMore(),"small");
  function loadMore(){
    for(const u of d.evidence_uses.slice(index,index+30)){
      const r=d.citations[u.ref], c=el("div",null,"citation-row");
      c.append(el("strong",r.audit_gap?"Evidence no longer available":r.title+" · v"+r.rev+" · "+r.locator));
      for(const role of u.roles)c.append(pill(role));
      if(!r.audit_gap){
        c.append(el("div",(r.quote||r.text||"").slice(0,420),"wrap tiny"));
        const jump=button("Open source",()=>setBusy(jump,async()=>inspect(r.version,r.region)),"small");c.append(jump);
      }
      cites.append(c);
    }
    index+=30;more.hidden=index>=d.evidence_uses.length;
  }
  loadMore();evidence.append(cites,more);card.append(evidence);
  const g=section("Evidence graph ("+d.graph.edges.length+" links)");
  const grid=el("div",null,"graph-list");
  const nodeLabels=new Map(d.graph.nodes.map(x=>[x.id,x.label]));
  const paths=d.graph.edges.filter(e=>e.role!=="contains");
  let gi=0;const grow=button("More graph links",()=>loadGraph(),"small");
  function loadGraph(){
    for(const edge of paths.slice(gi,gi+24)){
      grid.append(el("div",nodeLabels.get(edge.from)+" → "+nodeLabels.get(edge.to)+" · "+toWords(edge.role)));
    }
    gi+=24;grow.hidden=gi>=paths.length;
  }
  loadGraph();g.append(grid,grow);card.append(g);
  const o=section("Outcome comparisons ("+d.outcomes.length+")");
  for(const rec of d.outcomes)o.append(el("p",toWords(rec.status)+(rec.audit_gaps.length?" · evidence gap":"")+" · "+new Date(rec.created).toLocaleString()));
  if(d.request.outcome_key){
    o.append(el("p","Expected outcome was recorded before feedback. Add later result records with the Outcome source role.","muted tiny"));
    const verify=button("Compare recorded outcome",()=>setBusy(verify,async()=>{
      await api(appPath("/decisions/"+d.id+"/outcomes"),{method:"POST",body:{}});
      await showDecision(d.id);tell("Outcome comparison recorded.");
    }));o.append(verify);
  } else o.append(el("p","No expected outcome was recorded for this decision.","muted tiny"));
  card.append(o);
  const action=el("div",null,"action-row");
  action.append(link("Export JSON",appPath("/decisions/"+d.id+"/export?format=json")),
                link("Export Markdown",appPath("/decisions/"+d.id+"/export?format=md")),
                button("Continue with new evidence",()=>{
                  const req=d.request;byId("question").value=req.question;byId("mode").value=req.mode;
                  byId("rules").value=req.rules.join(", ");byId("fact-key").value=req.fact_key||"";
                  byId("expected").value="";byId("outcome-key").value="";
                  state.previous=d.id;updateMode();drawSelection();byId("question").focus();
                },"small"));
  card.append(action);
  byId("result").replaceChildren(card);
}
byId("decision-form").addEventListener("submit",e=>{
  e.preventDefault();
  const b=e.submitter,ws=state.ws;setBusy(b,async()=>{
    const mode=byId("mode").value;
    const paper={question:byId("question").value,mode,versions:[...state.selected.values()],
      fact_key:mode==="fact"?(byId("fact-key").value||null):null,
      rules:mode==="policy"?byId("rules").value.split(/[,\s]+/).filter(Boolean):[],
      outcome_key:byId("outcome-key").value||null,expected_outcome:byId("expected").value||null,previous:state.previous};
    const d=await api(appPath("/decisions",ws),{method:"POST",body:paper});
    if(state.ws!==ws)return;
    state.previous=null;state.shown=d;drawDecision(d);await refresh();
    byId("result").scrollIntoView({block:"nearest"});
  });
});
byId("show-audit").addEventListener("click",e=>setBusy(e.currentTarget,async()=>{
  const d=await api(appPath("/audit")),pane=el("div");
  pane.append(el("p",d.valid?"Hash chain is internally consistent.":"Hash chain is inconsistent.","notice"+(d.valid?"":" error")),el("p",d.limitation,"muted tiny"));
  for(const event of [...d.events].reverse().slice(0,100)){
    pane.append(el("div","#"+event.seq+" · "+toWords(event.kind)+" · "+new Date(event.created).toLocaleString(),"proof-row tiny"));
  }
  open("Workspace audit",pane);
}));
for(const id of ["new-workspace","start"])byId(id).addEventListener("click",newWorkspace);
byId("help").addEventListener("click",()=>open("Titanox guide",byId("guide-template").content.cloneNode(true)));
byId("show-upload").addEventListener("click",()=>uploadForm());
byId("reset-question").addEventListener("click",()=>{clearQuestion();byId("question").focus();});
byId("mode").addEventListener("change",updateMode);
byId("close-dialog").addEventListener("click",()=>dialog.close());
list.addEventListener("change",()=>choose(list.value).catch(e=>tell(e.message,true)));
byId("run-demo").addEventListener("click",e=>setBusy(e.currentTarget,async()=>{
  const d=await api("/api/demo",{method:"POST",body:{domain:byId("demo-domain").value,variant:byId("demo-variant").value}});
  await listWs(d.workspace.id);await showDecision(d.decision_id);
}));
Promise.all([api("/api/health").then(h=>state.neural=h.neural_suggestions),
             listWs(localStorage.getItem("titanox.workspace"))]).catch(e=>tell(e.message,true));
