import tempfile
import unittest
from pathlib import Path

from fastapi.testclient import TestClient
from titanox.api import create_app
from titanox.demo import SCENARIOS, ORACLE

MARK={"X-Titanox-Request":"1"}


class PipelineTest(unittest.TestCase):
    def setUp(self):
        t=tempfile.TemporaryDirectory()
        self.addCleanup(t.cleanup)
        self.path=Path(t.name)/"test.sqlite3"
        self.c=TestClient(create_app(self.path),base_url="http://127.0.0.1:8765")
        self.addCleanup(self.c.close)
        self.w=self.c.post("/api/workspaces",json={"name":"Test"},headers=MARK).json()["id"]
        self.base="/api/workspaces/"+self.w

    def post(self,path,payload=None):
        return self.c.post(self.base+path,json=payload or {},headers=MARK)

    def source(self,text,role="evidence",name="source.txt",replaces=None):
        result=self.c.post(self.base+"/sources",headers=MARK,
                           data={"role":role,**({"replaces":replaces} if replaces else {})},
                           files={"file":(name,text.encode(),"application/octet-stream")})
        self.assertEqual(result.status_code,201,result.text)
        return result.json()

    def run_decision(self,**kwargs):
        r=self.post("/decisions",{"question":"Fictional test question",**kwargs})
        self.assertEqual(r.status_code,201,r.text)
        return r.json()

    def get(self,suffix):
        return self.c.get(self.base+suffix)

    def test_two_domain_oracle(self):
        # Fixed expected values for all cases, not engine-derived.
        for domain in SCENARIOS:
            for v,expected in ORACLE.items():
                with self.subTest(domain=domain,variant=v):
                    t=self.c.post("/api/demo",json={"domain":domain,"variant":v},headers=MARK)
                    self.assertEqual(t.status_code,201,t.text)
                    d=t.json()
                    detail=self.c.get("/api/workspaces/"+d["workspace"]["id"]+"/decisions/"+d["decision_id"]).json()
                    self.assertEqual(detail["disposition"],expected)
                    self.assertIsNone(detail["calibrated_probability"])

    def test_version_and_deleted_history(self):
        original=self.source("FACT case.hours = 93 h")
        policy=self.source("RULE training: case.hours >= 80 h","policy")
        first=self.run_decision(versions=[original["id"],policy["id"]])
        replacement=self.source("FACT case.hours = 63 h",replaces=original["source_id"])
        revised=self.run_decision(previous=first["id"])
        self.assertEqual(revised["source_versions"],[policy["id"],replacement["id"]])
        self.assertEqual(first["disposition"],"SATISFIES_RULES")
        self.assertEqual(revised["disposition"],"VIOLATES_RULES")
        untouched=self.get("/decisions/"+first["id"]).json()
        self.assertEqual(untouched["source_versions"],first["source_versions"])
        impacted=self.get("/sources/"+original["source_id"]+"/deletion-impact").json()
        self.assertCountEqual(impacted["affected_decisions"],[first["id"],revised["id"]])
        blocked=self.c.delete(self.base+"/sources/"+original["source_id"],headers=MARK)
        self.assertEqual(blocked.status_code,409)
        ok=self.c.delete(self.base+"/sources/"+original["source_id"]+"?confirm=true",headers=MARK)
        self.assertEqual(ok.status_code,200)
        redacted=self.get("/decisions/"+first["id"]).json()
        self.assertTrue(redacted["historical_only"])
        self.assertEqual(redacted["disposition"],first["disposition"])
        self.assertFalse("93 h" in str(redacted))
        self.assertEqual(self.get("/versions/"+original["id"]+"/download").status_code,404)
        self.assertTrue(self.get("/audit").json()["valid"])

    def test_reference_isolation_and_historical_exports(self):
        a=self.source("FACT case.hours = 93 h")
        other=self.c.post("/api/workspaces",json={"name":"Other"},headers=MARK).json()["id"]
        b="/api/workspaces/"+other
        self.assertEqual(self.c.get(b+"/versions/"+a["id"]).status_code,404)
        self.assertEqual(self.c.post(b+"/decisions",headers=MARK,json={"question":"Isolated",
                    "versions":[a["id"]],"mode":"fact","fact_key":"case.hours"}).status_code,404)
        d=self.run_decision(mode="fact",fact_key="case.hours")
        self.assertEqual(d["answer"],"93 h")
        self.assertEqual(self.c.get(b+"/decisions/"+d["id"]).status_code,404)
        j=self.get("/decisions/"+d["id"]+"/export").json()
        self.assertEqual(j["answer"],d["answer"])
        md=self.get("/decisions/"+d["id"]+"/export?format=md").text
        self.assertIn("Grounded value: 93 h",md)
        self.assertIn("Advisory only",md)

    def test_duplicates_and_opposition(self):
        one=self.source("FACT x = 93 h")
        duplicate=self.source("FACT x = 93 h")
        self.source("RULE r: x >= 80 h","policy")
        d=self.run_decision()
        self.assertTrue(any("duplicate_evidence" in x["roles"] for x in d["evidence_uses"]))
        self.assertTrue(any(e["role"]=="condition" for e in d["graph"]["edges"]))
        two=self.source("FACT x = 76 h")
        d=self.run_decision()
        self.assertEqual(d["disposition"],"CONFLICT")
        self.assertTrue(any(e["role"]=="opposes" for e in d["graph"]["edges"]))
        self.assertEqual({x["version"] for x in d["evidence_uses"] if "opposing_evidence" in x["roles"]},
                         {one["id"],two["id"],duplicate["id"]})

    def test_unreviewed_prose_blocks_and_review_requires_exact_quote(self):
        self.source("FACT x = 93 h")
        a=self.source("A later report lists seventy-six hours.")
        self.source("RULE r: x >= 80 h","policy")
        d=self.run_decision()
        self.assertEqual(d["disposition"],"NEEDS_EVIDENCE")
        self.assertIn("selected_evidence_has_unreviewed_regions",d["issues"])
        reg=self.get("/versions/"+a["id"]).json()["regions"][0]
        route="/versions/"+a["id"]+"/regions/"+reg["id"]+"/annotation"
        self.assertEqual(self.post(route,{"quote":"text that isn't in source","statement":"FACT x = 76 h","confirmed":True}).status_code,422)
        r=self.post(route,{"quote":"seventy-six hours","statement":"FACT x = 76 h","confirmed":True})
        self.assertEqual(r.status_code,201,r.text)
        newer=self.run_decision(previous=d["id"])
        self.assertEqual(newer["disposition"],"CONFLICT")
        self.assertEqual(self.get("/decisions/"+d["id"]).json()["disposition"],"NEEDS_EVIDENCE")

    def test_no_permission_to_ignore_policy_text(self):
        self.source("FACT x = 5 mA")
        policy=self.source("Training policy\nRULE r: x >= 5 mA\nA second prerequisite applies.","policy")
        d=self.run_decision()
        self.assertEqual(d["disposition"],"NEEDS_EVIDENCE")
        row=self.get("/versions/"+policy["id"]).json()["regions"][0]
        z=self.post(f'/versions/{policy["id"]}/regions/{row["id"]}/annotation',
                    {"quote":row["text"],"nonmaterial":True,"confirmed":True})
        self.assertEqual(z.status_code,201)
        self.assertEqual(self.run_decision()["disposition"],"NEEDS_EVIDENCE")

    def test_rule_exceptions_and_incompatible_units(self):
        self.source("FACT case.current = 15 mA\nFACT case.exempt = true")
        self.source("RULE current: case.current >= 16 mA UNLESS case.exempt = true","policy")
        d=self.run_decision()
        self.assertEqual(d["checks"][0]["status"],"not_applicable")
        self.assertEqual(d["disposition"],"ABSTAIN")
        unit=self.source("RULE voltage: case.current >= 16 V","policy")
        d=self.run_decision(rules=["voltage"])
        self.assertEqual(d["disposition"],"NEEDS_EVIDENCE")
        self.assertEqual(d["checks"][0]["condition"]["reason"],"incompatible_type_or_unit")

    def test_conflicting_rule_versions_are_not_resolved_by_filename(self):
        self.source("FACT x = 10 h")
        self.source("RULE duration: x >= 5 h","policy")
        self.source("RULE duration: x >= 15 h","policy","newer.txt")
        self.assertEqual(self.run_decision()["disposition"],"CONFLICT")

    def test_outcome_is_relative_and_no_automatic_learning(self):
        self.source("FACT x = 93 h")
        d=self.run_decision(mode="fact",fact_key="x",outcome_key="case.actual",expected_outcome='"approved"')
        r=self.source('FACT case.actual = "declined"',"outcome")
        out=self.post("/decisions/"+d["id"]+"/outcomes").json()
        self.assertEqual(out["status"],"differs")
        self.assertEqual(out["learning_case"],"candidate_for_review")
        self.assertEqual(self.get("/decisions/"+d["id"]).json()["answer"],"93 h")
        self.source('FACT case.actual = "approved"',"outcome")
        out=self.post("/decisions/"+d["id"]+"/outcomes",{"versions":[r["id"]]}).json()
        self.assertEqual(out["status"],"outcome_conflict")
        self.assertEqual(self.get("/decisions/"+d["id"]).json()["disposition"],"GROUNDED_ANSWER")

    def test_ledger_binds_frozen_decision_integrity(self):
        from sqlite3 import connect
        self.source("FACT x = 93 h")
        d=self.run_decision(mode="fact",fact_key="x")
        self.assertTrue(self.get("/audit").json()["decision_hashes_valid"])
        with connect(self.path) as db:
            db.execute("UPDATE decision SET request=? WHERE id=?",('{"changed":true}',d["id"]))
        result=self.get("/audit").json()
        self.assertTrue(result["event_chain_valid"])
        self.assertFalse(result["decision_hashes_valid"])
        self.assertFalse(result["valid"])

    def test_request_gate_and_no_remote_model_by_default(self):
        self.assertEqual(self.c.get("/api/health",headers={"Host":"attacker.example"}).status_code,403)
        self.assertEqual(self.c.post("/api/workspaces",json={"name":"No marker"}).status_code,403)
        self.assertEqual(self.c.post("/api/workspaces",json={"name":"Bad origin"},
                                      headers={**MARK,"Origin":"https://attacker.example"}).status_code,403)
        a=self.source("FACT x = 93 h")
        q=self.get("/versions/"+a["id"]).json()["regions"][0]["id"]
        r=self.post(f'/versions/{a["id"]}/regions/{q}/suggestions')
        self.assertEqual(r.status_code,409)
        self.assertIn("no-store",self.c.get("/").headers["cache-control"])


if __name__=="__main__":
    unittest.main()
