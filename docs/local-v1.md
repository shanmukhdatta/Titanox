# Titanox local v1: operating notes

## Scope and source contract

The implemented path is workspace → immutable source versions → typed candidates and their review state → opposition search over selected regions → symbolic checks → evidence-linked disposition → persisted decision and outcome records. The UI and JSON/Markdown exports use the same decision record. A digest and locator identify each source version and region. Titanox itself does not send uploads to a hosted model.

| Accepted format | Region locator | Automatic grounding |
| --- | --- | --- |
| TXT / Markdown | Line | Exact FACT or RULE statements |
| CSV | Row / cell range | Recognized field/key, value, optional unit headers; otherwise review |
| XLSX | Sheet / row / cell range | Same header scheme, values only; formula workbooks require a values-only copy |
| DOCX | Paragraph / line or table row | Exact statements or recognized table columns |
| PDF | Page / extracted line | Complete exact statements in text pages; bounded OCR on up to three scanned pages is review-only |
| PNG / JPEG | OCR line and bounding box | Never automatic; human review is required |

Default limits: 8 MiB per upload, 128 MiB of original bytes per workspace, at most 32 PDF pages, 12-megapixel images, 48 versions per decision and one version per source. Parsing is done in a bounded subprocess with no planned network calls. That subprocess is not hardened OS isolation. Images use English OCR; empty or partially unreadable scanned inputs can be rejected rather than assumed harmless. PDF extraction does not guarantee visual reading order; inspect it before important use. Office headers, footers, drawings and embedded objects are not automatically interpreted.

## Controlled rule examples

    FACT case.hours = 93 h
    FACT case.submitted = 2026-12-07
    FACT case.eligible = true
    FACT case.category = "standard"

    RULE minimum: case.hours >= 80 h
    RULE window: case.submitted <= 2026-12-31 AND case.eligible = true
    RULE waiver: (case.hours >= 80 h OR case.eligible = true) UNLESS case.category = "waived"

AND, OR, NOT and parentheses combine comparisons. A top-level UNLESS specifies an exception. Dates must be ISO calendar dates. Boolean and quoted text values use equality or inequality; numbers use finite decimal arithmetic, compatible exact units, and comparisons. Common spellings such as hours and hrs normalize to h. The app does not guess conversions when units differ.

If sources conflict on a material field or define the same rule differently, a conflict is explicit. No preference is inferred from upload order, filename or assistant confidence. Unacknowledged policy text or case evidence may contain opposing information, so the system blocks an unqualified result until you inspect it. A cited exact quote supports inspecting a human mapping; the system does not prove the attester interpreted it correctly. Rules are evaluated only against the selected source snapshot. Selecting a subset is not a claim of full compliance with an unprovided policy. Duplicate copies do not establish independent corroboration.

## Audit, deletion and feedback

- A decision persists its scope, disposition, citations, roles, rule checks, gaps, input, and engine version before the UI receives the result. A continuation creates another record. The audit links operations with hashes and cross-checks stored decision records; anyone able to rewrite the entire database could forge the chain. There is no external audit anchor.
- Deleting a source requires confirmation after showing affected records. Titanox clears original bytes, extracted text and source mappings from its active database, and retains version IDs, SHA-256 digests, decision statuses and explicit gaps. A historical result with missing evidence is not a freshly verified answer. Separately supplied questions, typed outcomes, previously exported reports, backups and filesystem-level copies are not erased by deleting the source.
- A prospective outcome requires an expected value and field recorded before the outcome record. Check all current outcome sources for opposing records. A verified difference is a review candidate, not proof of why a prediction failed. No automatic model retraining, evidence-ranker updates or cross-workspace learning is enabled.
- The optional Ollama adapter requests proposals against one chosen region via the hard-coded loopback service. It follows no redirects. It can only propose mappings; a human still reviews the source.

## Evidence for this release

This branch starts fresh from the design scaffold. It does not restore legacy runtime or claim approved formal design gates. The tests cover the normal workflow in two unrelated fictional settings, exact locations, malformed input, typed checks, exceptions, source replacement, deletion, scoped lookups, exports, outcome conflicts and local request controls.

Pending beyond this release: independent real-world evaluation and calibration, richer neural grounding and policy-priority translation, a measured feedback-learning activation and rollback process, OS-isolated parsing, signed audit anchors, remote authentication, multi-user access and deployment.

Pinned runtime dependencies are listed in requirements.txt. Upstream licenses supplied by the projects: FastAPI and python-docx MIT; pypdf and Uvicorn BSD-3-Clause; python-multipart Apache-2.0; openpyxl MIT; Pillow MIT-CMU; defusedxml PSF. Optional OCR tools and models have separate terms. This note does not grant or infer a license for Titanox itself or uploaded content.
