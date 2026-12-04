# Multi-domain acceptance demonstration

Run the held-out behavior suite on macOS with Python 3.9 or newer, Swift, and
Pillow installed:

```sh
PYTHONDONTWRITEBYTECODE=1 python3 -m unittest discover -s tests -p test_multidomain_acceptance.py -v
```

The tests use the public HTTP routes through the repository's in-process
transport. They upload real PDF, DOCX, CSV, XLSX, PNG, and JPEG files into
fresh private workspaces. The cases are distinct from the income examples and
the `bounded-docx-v1` calibration fixture.

| Domain and case | Operations and observed behavior |
| --- | --- |
| Community grant, supported | Upload a DOCX rule requiring 80 HRS and a CSV reporting 93 HRS. A run records an approved Decision, a satisfied rule check and Proof Obligation, a navigable CSV cell, and matching JSON and text audits. The unfamiliar case has no numerical Confidence Score. |
| Equipment safety, violation | An inspection application with 14 CYC against a DOCX limit of 12 CYC is rejected with a violated check and an XLSX cell in its proof path. |
| Community grant, conflict and missing fact | Two CSV reports of 93 and 63 HRS produce a disputed prerequisite and no approval. Running with only the grant rule creates a Pending Decision; supplying 86 HRS continues it, links the new Decision, and preserves the earlier record. |
| Equipment safety, factual evidence | A selectable PDF gives an inspection date with a page citation. A later PDF result contradicts a frozen expected inspection date. An updated version of the original PDF supports a Correction, activates a versioned workspace evidence guard after regression and broader evaluation, and leaves the original Decision unchanged. Reusing the superseded Source Version cannot repeat its old answer. |
| Equipment safety, visual artifacts | A PNG and JPEG relay diagram are decoded, saved, and viewable as whole-image regions. Runs expose a visual interpretation failure and request readable evidence without inventing a connection claim. |
| Later Outcome | A grant result DOCX reports `Grant status: rejected.` after an approved Decision. The Outcome is verified relative to that supplied record, the prediction is marked mismatched, and justification at decision time remains a separate assessment. |

These are current behavior checks, not evidence of general natural-language
reasoning. The policy grammar is bounded to its documented sentence form.
Visual chart and diagram content is not interpreted in this runtime; selecting
an image blocks answers that depend on visual content, while a separately supported text answer can proceed with the image recorded as excluded evidence. The learner currently corrects only a
superseded quoted PDF region in one Workspace. Mixed questions, unhandled
policy clauses, and spreadsheet opposing-evidence searches use bounded lexical
checks that cannot establish general natural-language coverage. The broader
product acceptance claim still requires live provider access and evaluation on
unfamiliar cases.

An optional Groq provider path can now propose a whole-region text passage or
an observation from a selected image. Both remain provisional because a model
candidate has not independently established relevance or visual correctness.
The tests use fake provider responses; this sandbox cannot reach Groq, and a
live key was intentionally not used.
