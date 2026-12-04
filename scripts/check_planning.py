#!/usr/bin/env python3
"""Read-only structural check for the planning ledger; not a security/semantic review."""
import argparse
import hashlib
import json
import re
from pathlib import Path

STATUSES = {"PENDING", "PENDING_REVIEW", "IN_PROGRESS", "APPROVED", "BLOCKED", "NEEDS_REVIEW"}
OVERALL = {"NOT_STARTED", "IN_PROGRESS", "DESIGN_INCOMPLETE", "DESIGN_COMPLETE_WITH_BLOCKERS", "DESIGN_READY_FOR_USER_REVIEW"}
GATES = {"requirements", "contract", "security", "resource_fit", "research_license", "coherence", "acceptance_tests", "audit_integrity"}
ID = re.compile(r"OBJ-\d{2}")


def check(root):
    root = Path(root).resolve()
    errors = []

    def read(rel):
        path = root / rel
        if not path.resolve().is_relative_to(root) or not path.is_file():
            errors.append(f"missing or unsafe file: {rel}")
            return ""
        try:
            return path.read_text(encoding="utf-8")
        except (OSError, UnicodeError) as exc:
            errors.append(f"unreadable {rel}: {exc}")
            return ""

    def digest(rel):
        path = root / rel
        if not path.resolve().is_relative_to(root) or not path.is_file():
            errors.append(f"missing or unsafe evidence: {rel}")
            return None
        return hashlib.sha256(path.read_bytes()).hexdigest()

    def load(rel):
        try:
            v = json.loads(read(rel))
            if not isinstance(v, dict):
                raise ValueError("expected object")
            return v
        except (ValueError, TypeError) as exc:
            errors.append(f"invalid manifest {rel}: {exc}")
            return {}

    def verify_files(manifest, required, label):
        files = manifest.get("files")
        if not isinstance(files, dict):
            errors.append(f"{label}: files map missing")
            return {}
        if not required.issubset(files):
            errors.append(f"{label}: missing evidence entries {sorted(required - files.keys())}")
        for path, expected in files.items():
            if not isinstance(expected, str) or not re.fullmatch(r"[0-9a-f]{64}", expected) or digest(path) != expected:
                errors.append(f"{label}: invalid/stale hash {path}")
        return files

    def positive(v):
        return type(v) is int and v > 0

    def reviewer(v):
        return isinstance(v, str) and bool(v.strip())

    registry = read("OBJECTIVES.md")
    progress = read("PROGRESS.md")
    plan = read("PLAN.md")
    architecture = read("ARCHITECTURE.md")
    ids = re.findall(r"^\|\s*(OBJ-\d{2})\s*\|", registry, re.M)
    expected = ids
    if not ids or len(ids) != len(set(ids)):
        errors.append("objective registry must contain at least one unique objective ID")
    initial = {}
    for line in registry.splitlines():
        if not re.match(r"^\|\s*OBJ-\d{2}\s*\|", line):
            continue
        fields = [s.strip() for s in line.strip("|").split("|")]
        if len(fields) >= 3:
            initial[fields[0]] = ID.findall(fields[2])
    pending, seen = set(), set()
    def check_initial(oid):
        if oid in pending:
            errors.append(f"registry dependency cycle at {oid}")
            return
        if oid in seen:
            return
        pending.add(oid)
        for dep in initial.get(oid, []):
            if dep == oid or dep not in expected:
                errors.append(f"{oid}: invalid registry dependency {dep}")
            else:
                check_initial(dep)
        pending.remove(oid)
        seen.add(oid)
    for oid in expected:
        check_initial(oid)
    for doc, body in [("PLAN.md", plan), ("ARCHITECTURE.md", architecture)]:
        for heading_id in re.findall(r"^## (OBJ-\d{2}) — .+", body, re.M):
            if heading_id not in expected:
                errors.append(f"{doc}: active heading outside registry: {heading_id}")
    rows = {}
    for line in progress.splitlines():
        if not re.match(r"^\|\s*OBJ-\d{2}\s*\|", line):
            continue
        fields = [s.strip() for s in line.strip("|").split("|")]
        if len(fields) != 7:
            errors.append(f"bad ledger row: {line}")
            continue
        oid, status, attempt, revision, adr, gate, reason = fields
        if oid in rows:
            errors.append(f"duplicate row: {oid}")
        if status not in STATUSES or not attempt.isdigit() or (revision != "—" and not (revision.isdigit() and int(revision) > 0)):
            errors.append(f"invalid status/counters: {oid}")
            continue
        rows[oid] = (status, int(attempt), None if revision == "—" else int(revision), adr, gate, reason)
        if status == "BLOCKED" and (not reason or reason == "—" or not re.search(r"owner\s*:", reason, re.I) or not re.search(r"next\s*:", reason, re.I)):
            errors.append(f"{oid}: blocked row requires reason, owner: and next:")
    if list(rows) != expected:
        errors.append("ledger must contain each objective exactly once in registry order")
    approved = {oid: row[2] for oid, row in rows.items() if row[0] == "APPROVED"}
    deps = {}
    for oid, (status, attempt, revision, adr, gate, reason) in rows.items():
        if status != "APPROVED":
            if revision is not None or adr != "—" or gate != "—":
                errors.append(f"{oid}: nonapproved row retains active approval links")
            # Candidate sections may exist only as explicitly historical references, not accepted headings.
            for doc, body in [("PLAN.md", plan), ("ARCHITECTURE.md", architecture)]:
                if re.search(rf"^## {oid} — .+", body, re.M):
                    errors.append(f"{oid}: {doc} has an accepted heading without current approval")
            continue
        if not positive(revision) or attempt < 1 or adr != f"decisions/ADR-{oid}-r{revision}.md":
            errors.append(f"{oid}: invalid active ADR/revision/attempt")
        for doc, body in [("PLAN.md", plan), ("ARCHITECTURE.md", architecture)]:
            if len(re.findall(rf"^## {oid} — .+", body, re.M)) != 1:
                errors.append(f"{oid}: {doc} requires exactly one accepted objective heading")
        prefix = f"research/{oid}/attempt-{attempt:03d}/"
        if gate != prefix + "gate.json":
            errors.append(f"{oid}: active gate path must match current attempt")
        m = load(gate)
        if m.get("objective") != oid or m.get("revision") != revision or m.get("attempt") != attempt or m.get("verdict") != "PASS" or not reviewer(m.get("independent_reviewer")):
            errors.append(f"{oid}: manifest identity/revision/verdict/reviewer mismatch")
        if m.get("gates") != {key: "PASS" for key in GATES}:
            errors.append(f"{oid}: mandatory gates must all PASS")
        files = verify_files(m, {adr, *(prefix + n for n in ["requirements.md", "synthesis.md", "architecture-delta.md", "review.md"])}, oid)
        if not any(re.fullmatch(re.escape(prefix) + r"research-0[1-3]\.md", f) for f in files):
            errors.append(f"{oid}: missing research report")
        facts = m.get("preflight_facts")
        if not isinstance(facts, list) or not facts or not all(isinstance(f, str) and f.strip() for f in facts) or not read("research/PREFLIGHT.md").strip():
            errors.append(f"{oid}: missing preflight fact references")
        d = m.get("dependencies")
        if not isinstance(d, dict):
            errors.append(f"{oid}: missing dependency revision map")
            continue
        deps[oid] = d
        if not set(initial.get(oid, [])).issubset(d):
            errors.append(f"{oid}: manifest omits registry prerequisite")
        for other, rev in d.items():
            if other == oid or not positive(rev) or other not in approved or approved[other] != rev:
                errors.append(f"{oid}: stale/unapproved dependency {other} r{rev}")
    visiting, done = set(), set()
    def visit(oid):
        if oid in visiting:
            errors.append(f"approved hard dependency cycle at {oid}")
            return
        if oid in done:
            return
        visiting.add(oid)
        for other in deps.get(oid, {}):
            visit(other)
        visiting.remove(oid)
        done.add(oid)
    for oid in deps:
        visit(oid)
    overall = re.findall(r"^Overall:\s*`(\w+)`", progress, re.M)
    if len(overall) != 1 or overall[0] not in OVERALL:
        errors.append("invalid overall status")
    elif overall[0] == "NOT_STARTED" and any(r[0] not in {"PENDING", "PENDING_REVIEW"} or r[1] for r in rows.values()):
        errors.append("NOT_STARTED contradicts objective progress")
    elif overall[0] == "DESIGN_COMPLETE_WITH_BLOCKERS" and (any(r[0] not in {"APPROVED", "BLOCKED"} for r in rows.values()) or not any(r[0] == "BLOCKED" for r in rows.values())):
        errors.append("complete-with-blockers requires all objectives terminal and at least one blocked")
    elif overall[0] == "DESIGN_READY_FOR_USER_REVIEW":
        if set(approved) != set(expected):
            errors.append("READY requires all objectives approved")
        # Required blocker rows must be explicitly marked RESOLVED in their severity cell.
        for line in progress.splitlines():
            if re.match(r"^\|\s*BLOCK-\d+\s*\|", line):
                fields = [s.strip() for s in line.strip("|").split("|")]
                if len(fields) < 3 or fields[2].lower() not in {"informational", "resolved", "not applicable"}:
                    errors.append(f"READY has unresolved blocker: {fields[0]}")
        final = load("research/final-gate.json")
        if final.get("verdict") != "PASS" or not reviewer(final.get("independent_reviewer")) or final.get("revisions") != approved:
            errors.append("final review is missing or stale")
        required = {"PLAN.md", "ARCHITECTURE.md", "OBJECTIVES.md", "PROBLEM_STATEMENT.md", "research/PREFLIGHT.md", "research/FINAL_REVIEW.md", "IDEA.md", "CONSTRAINTS.md", "AGENTS.md", "PLANNING_PROFILE.md", "references/README.md"}
        if (root / "GLOSSARY.md").exists():
            required.add("GLOSSARY.md")
        verify_files(final, required, "final review")
    return errors, len(approved), len(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path(__file__).resolve().parents[1])
    args = parser.parse_args()
    errors, approved, total = check(args.root)
    for error in errors:
        print(f"ERROR: {error}")
    print(f"PLANNING STRUCTURE: {'FAIL' if errors else 'PASS'} ({approved}/{total} approved; not a semantic review)")
    return 1 if errors else 0


if __name__ == "__main__":
    raise SystemExit(main())
