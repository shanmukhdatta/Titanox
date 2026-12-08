"""Fictional fixtures. Expected outcomes are written independently of the engine."""
from __future__ import annotations

from .service import created_workspace, make_decision, upload

SCENARIOS = {
    "capacity": {
        "name":"Harbor Training Grant", "subject":"case.hours", "unit":"hours", "threshold":"80",
        "pass":"93", "fail":"63", "question":"Does Harbor meet the fictional grant training-hour rule?",
        "policy":"RULE training: case.hours >= 80 hours\n",
    },
    "calibration": {
        "name":"Bench Calibration Review", "subject":"loop.current", "unit":"mA", "threshold":"16.10",
        "pass":"16.04", "fail":"16.15", "question":"Does the fictional transmitter reading meet the recorded test band?",
        "policy":"RULE test_band: loop.current >= 15.90 mA AND loop.current <= 16.10 mA\n",
    },
}
ORACLE = {"pass":"SATISFIES_RULES","fail":"VIOLATES_RULES",
          "conflict":"CONFLICT","missing":"NEEDS_EVIDENCE"}


def seed(store,domain="capacity",variant="pass",run=True):
    d=SCENARIOS[domain]
    with store.tx(write=True) as db:
        w=created_workspace(db,"Demo · "+d["name"]+" · "+variant)
    wid=w["id"]
    upload(store,wid,"policy.txt","Fictional policy","policy",d["policy"].encode())
    def evidence(value,title):
        s=f"field,value,unit\n{d['subject']},{value},{d['unit']}\n"
        upload(store,wid,"reading.csv",title,"evidence",s.encode())
    if variant!="missing":
        evidence(d["fail"] if variant=="fail" else d["pass"],"Fictional submitted record")
    if variant=="conflict":
        evidence(d["fail"],"Fictional conflicting record")
    decision=None
    if run:
        with store.tx(write=True) as db:
            decision=make_decision(db,wid,{"mode":"policy","question":d["question"],"rules":[],
                                         "outcome_key":"case.actual","expected_outcome":'"compliant"'})
        if decision["disposition"]!=ORACLE[variant]:
            raise AssertionError("Demo result did not match the preregistered fixture expectation.")
    return {"workspace":w,"decision":decision,"expected":ORACLE[variant]}
