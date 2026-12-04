"""Synthetic tests for planning validator; no application or official evaluator tests."""
import hashlib
import json
import tempfile
import unittest
from pathlib import Path

from check_planning import check, GATES

class PlanningCheckTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        # Independent synthetic starting state, not dependent on future actual progress.
        ids = [f"OBJ-{i:02d}" for i in range(1, 4)]
        self.put("OBJECTIVES.md", "\n".join(f"| {oid} | Synthetic |" for oid in ids))
        self.put("PROGRESS.md", "Overall: `IN_PROGRESS`\n" + "\n".join(f"| {oid} | PENDING | 0 | — | — | — | — |" for oid in ids))
        self.put("PLAN.md", "# Synthetic plan\n")
        self.put("ARCHITECTURE.md", "# Synthetic architecture\n")
        self.put("research/PREFLIGHT.md", "Synthetic fact for tests only\n")

    def put(self, rel, content):
        path = self.root / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(content, encoding="utf-8")

    def get(self, rel):
        return (self.root / rel).read_text(encoding="utf-8")

    def replace(self, rel, old, new):
        text = self.get(rel)
        self.assertIn(old, text)
        self.put(rel, text.replace(old, new, 1))

    def approve(self, oid, deps=None):
        prefix = f"research/{oid}/attempt-001/"
        adr = f"decisions/ADR-{oid}-r1.md"
        files = [adr] + [prefix + n for n in ["requirements.md", "research-01.md", "synthesis.md", "architecture-delta.md", "review.md"]]
        for rel in files:
            self.put(rel, "Synthetic test evidence only\n")
        m = {"objective": oid, "revision": 1, "attempt": 1, "verdict": "PASS", "independent_reviewer": "synthetic fixture", "gates": dict.fromkeys(GATES, "PASS"), "dependencies": deps or {}, "preflight_facts": ["Synthetic fact"], "files": {p: hashlib.sha256((self.root / p).read_bytes()).hexdigest() for p in files}}
        self.put(prefix + "gate.json", json.dumps(m))
        self.replace("PROGRESS.md", f"| {oid} | PENDING | 0 | — | — | — | — |", f"| {oid} | APPROVED | 1 | 1 | {adr} | {prefix}gate.json | — |")
        for doc in ["PLAN.md", "ARCHITECTURE.md"]:
            self.put(doc, self.get(doc) + f"\n## {oid} — Synthetic\n")

    def errors(self):
        return check(self.root)[0]

    def test_empty_ledger_passes(self):
        self.assertEqual(self.errors(), [])

    def test_duplicate_row_rejected(self):
        self.put("PROGRESS.md", self.get("PROGRESS.md") + "\n| OBJ-01 | PENDING | 0 | — | — | — | — |")
        self.assertTrue(self.errors())

    def test_unsubstantiated_approval_rejected(self):
        self.replace("PROGRESS.md", "OBJ-01 | PENDING | 0", "OBJ-01 | APPROVED | 1")
        self.assertTrue(self.errors())

    def test_valid_evidence_passes(self):
        self.approve("OBJ-01")
        self.approve("OBJ-02", {"OBJ-01": 1})
        self.assertEqual(self.errors(), [])

    def test_stale_evidence_hash_rejected(self):
        self.approve("OBJ-01")
        self.put("research/OBJ-01/attempt-001/synthesis.md", "changed after review")
        self.assertTrue(any("hash" in e for e in self.errors()))

    def test_stale_dependency_rejected(self):
        self.approve("OBJ-01")
        self.approve("OBJ-02", {"OBJ-01": 2})
        self.assertTrue(any("dependency" in e for e in self.errors()))

    def test_cycle_rejected(self):
        self.approve("OBJ-01", {"OBJ-02": 1})
        self.approve("OBJ-02", {"OBJ-01": 1})
        self.assertTrue(any("cycle" in e for e in self.errors()))

    def test_blocked_requires_owner_and_action(self):
        self.replace("PROGRESS.md", "OBJ-01 | PENDING | 0 | — | — | — | —", "OBJ-01 | BLOCKED | 1 | — | — | — | contract gap")
        self.assertTrue(any("owner" in e for e in self.errors()))

    def test_false_ready_rejected(self):
        self.replace("PROGRESS.md", "`IN_PROGRESS`", "`DESIGN_READY_FOR_USER_REVIEW`")
        self.assertTrue(any("READY" in e for e in self.errors()))

    def test_unapproved_accepted_section_rejected(self):
        self.put("PLAN.md", "# plan\n## OBJ-01 — premature approval\n")
        self.assertTrue(any("without current approval" in e for e in self.errors()))

    def test_final_review_hash_required(self):
        for i in range(1, 4):
            self.approve(f"OBJ-{i:02d}")
        self.replace("PROGRESS.md", "`IN_PROGRESS`", "`DESIGN_READY_FOR_USER_REVIEW`")
        self.put("research/FINAL_REVIEW.md", "Synthetic final review")
        files = ["PLAN.md", "ARCHITECTURE.md", "OBJECTIVES.md", "PROBLEM_STATEMENT.md", "research/PREFLIGHT.md", "research/FINAL_REVIEW.md", "IDEA.md", "CONSTRAINTS.md", "AGENTS.md", "PLANNING_PROFILE.md", "references/README.md"]
        for name in files:
            if not (self.root / name).exists():
                self.put(name, "Synthetic fixture")
        self.put("PROBLEM_STATEMENT.md", "Synthetic source index")
        self.put("research/final-gate.json", json.dumps({"verdict": "PASS", "independent_reviewer": "synthetic reviewer", "revisions": {f"OBJ-{i:02d}": 1 for i in range(1, 4)}, "files": {p: hashlib.sha256((self.root / p).read_bytes()).hexdigest() for p in files}}))
        self.assertEqual(self.errors(), [])
        self.put("PLAN.md", self.get("PLAN.md") + "changed")
        self.assertTrue(any("final review" in e for e in self.errors()))


    def test_empty_registry_rejected(self):
        self.put("OBJECTIVES.md", "# Empty")
        self.assertTrue(any("registry" in e for e in self.errors()))

    def test_duplicate_registry_rejected(self):
        self.put("OBJECTIVES.md", self.get("OBJECTIVES.md") + "\n| OBJ-01 | Duplicate |")
        self.assertTrue(any("registry" in e for e in self.errors()))

    def test_registry_unknown_dependency_rejected(self):
        self.replace("OBJECTIVES.md", "| OBJ-01 | Synthetic |", "| OBJ-01 | Synthetic | OBJ-99 |")
        self.assertTrue(any("dependency" in e for e in self.errors()))

    def test_registry_cycle_rejected(self):
        self.replace("OBJECTIVES.md", "| OBJ-01 | Synthetic |", "| OBJ-01 | Synthetic | OBJ-02 |")
        self.replace("OBJECTIVES.md", "| OBJ-02 | Synthetic |", "| OBJ-02 | Synthetic | OBJ-01 |")
        self.assertTrue(any("cycle" in e for e in self.errors()))

    def test_registry_prerequisite_must_be_reviewed(self):
        self.replace("OBJECTIVES.md", "| OBJ-02 | Synthetic |", "| OBJ-02 | Synthetic | OBJ-01 |")
        self.approve("OBJ-02")
        self.assertTrue(any("prerequisite" in e for e in self.errors()))

    def test_reopened_approval_links_rejected(self):
        self.approve("OBJ-01")
        self.replace("PROGRESS.md", "OBJ-01 | APPROVED", "OBJ-01 | NEEDS_REVIEW")
        self.assertTrue(any("active approval links" in e for e in self.errors()))

    def test_unknown_active_heading_rejected(self):
        self.put("PLAN.md", "# Plan\n## OBJ-99 — Unknown accepted design\n")
        self.assertTrue(any("outside registry" in e for e in self.errors()))

if __name__ == "__main__":
    unittest.main()
