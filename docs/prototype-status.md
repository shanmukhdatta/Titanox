# TrustChain AI prototype — recorded behavior at the design merge

> Historical product-implementation README preserved from Titanox `main` at commit `48cef6efcee3b0f31a58bef9ecf6911c6b97cd5c`. The prototype's code directory remains `trustchain/`. This document describes recorded behavior and limitations; it is not a fresh test report or proof of the proposed 19-DG architecture. For the product entry point see [../README.md](../README.md).

## Original prototype README (historical snapshot)

The [multi-domain acceptance demonstration](multidomain-acceptance.md)
exercises held-out grant and equipment cases through the public HTTP workflow
and records the remaining interpretation limits.

This repository contains an offline-first slice of the private decision workspace. It supports account creation, sign-in, private sessions, selectable-text PDF upload, source selection, and a cited quotation answer. A decision record preserves the selected source versions, used passage, and a minimal operational Evidence Graph. The citation opens the original PDF at its page.

The PDF answerer quotes a relevant passage selected by word overlap. For DOCX policy decisions, the app extracts WordprocessingML paragraphs and checks one bounded, complete rule form against an application passage. For example, `Approve applications when annual income is at least 50000 USD; otherwise reject.` and `Annual income: 62000 USD.` produce a cited approval with a graph proof path. The grammar also accepts `at most`, `greater than`, and `less than`, with a matching field and unit. Other policy wording, multiple rules, missing inputs, and contradictory inputs cannot establish an outcome; the decision states the uncertainty. This is a narrow executable grammar, not general natural-language policy interpretation. Scanned PDFs need OCR and are rejected explicitly. PDF extraction uses macOS PDFKit through a Swift helper, so this slice requires macOS and Swift in addition to Python.

Run with Python 3.9 or newer. Install Pillow for PNG/JPEG decoding:

```sh
python3 -m pip install -r requirements.txt
python3 -m trustchain.app --host 127.0.0.1 --port 8000 --db trustchain.sqlite3
```

PNG and JPEG uploads are decoded and saved with a whole-image viewer. Without
a configured vision provider, the runtime cannot read chart labels, diagrams,
or other visual facts. The extraction status is shown as failed, and a
decision that depends on the image requests readable evidence. Replacing the
image preserves the prior version; it does not add interpretation capability.

## Optional Groq candidate path

Open the project-root `.env` file and paste a newly created key after
`GROQ_API_KEY=`. The file is ignored by Git; `.env.example` shows the format.
The app reads this file automatically, so no terminal `export` is needed.
Do not use a key that was pasted into chat; revoke it and generate a new one.
The default text model is `openai/gpt-oss-120b`, and the default vision model
is `qwen/qwen3.8-27b`. You may change either model in `.env` if Groq supports
it for the corresponding input type. Never put a key in a source file or
browser request. The app sends the question and bounded selected
passages or a selected image to Groq; the key stays on the server. For a
factual text question the lexical search cannot answer, a Groq-selected
passage is shown only when it matches a complete stored Source Region. It
remains **provisional**, since exact text matching cannot establish that the
passage answers the question. Differing selected passages block a single-source
suggestion. Policy and spreadsheet rule checks remain deterministic. A Groq
image observation is also shown with a whole-image citation as **provisional**,
with no verified Material Claim or numeric Confidence Score. Missing
credentials, network failures, and invalid model output preserve an explicit
request for evidence. This path has fake-provider behavior tests; a live call
has not been verified in the development sandbox.

Open <http://127.0.0.1:8000>. Keep the database file private. To run the behavior test:

```sh
python3 -m unittest discover -s tests -v
```

The test exercises HTTP request and response handling through an in-process transport because the development sandbox does not permit local socket binding.

Decision runs use `POST /api/sessions/{id}/runs`, `GET /api/runs/{id}` and
`GET /api/sessions/{id}/runs`. A run freezes the selected source version IDs,
records `queued`, `answering`, and a terminal event, and preserves failures and
cancellations for inspection. `POST /api/runs/{id}/cancel` cancels an active run;
`POST /api/runs/{id}/retry` starts a new attempt from a failed or cancelled
run's saved selection. The browser displays these events and controls.

The current answerer is one synchronous operation. Cancellation is checked
before and after that operation; it cannot interrupt answer work mid-step.
Source extraction happens separately during upload. Background workers are
process-local. On server startup, any persisted `queued` or `answering` run
left by an interrupted process is marked `failed` with a restart reason and a
new terminal event. Its earlier events and frozen source selection remain
available, and the owner can retry it. Startup recovery does not resume or
cancel answer work mid-step; durable execution and finer progress stages
require a durable queue and a decomposed answer pipeline.

## Evidence and confidence assessment

Each saved Decision Record includes per-claim Evidence Scores. The versioned
`evidence-rubric-v1` score is a transparent support ranking for a cited Source
region: direct proof-path participation (40 points), readable extraction (15 of
20 because accuracy has not been independently checked), established authority
(up to 10), temporal relevance (up to 10), independent corroboration (up to
10), and absence of observed contradiction (10). Unestablished components get
zero points and an explanation. These points are not a correctness probability.

The separately versioned `bounded-docx-v1` evaluation fixture has 24
pre-labeled, synthetic cases separate from implementation examples and tuning.
It tests the existing policy decision and proof gate against four comparators,
boundary values, and both approval and rejection labels. The numerator,
denominator, fixture digest, every observed result, and assumptions are frozen
in each Decision Record. For an approved decision matching the exact two-source
DOCX grammar and evaluated value range, the app shows a **narrow empirical
reliability estimate** using a one-bin Beta(1,1) posterior predictive value
from the 12 held-out approval cases. This is not broad calibration or a claim
about arbitrary documents or real-world truth. It does not evaluate source
authenticity or unfamiliar policy wording.

Other decisions show qualitative uncertainty without a number. In particular,
a violated rule, unresolved proof obligation, conflict, unsupported policy, or
different document workflow cannot inherit this estimate. No citation count,
Evidence Score, or model self-rating substitutes for evaluation. Broader
numeric confidence needs independently labeled cases from relevant domains
and question types.

## Corrections and learning

The current feedback learner applies to quoted factual PDF passages with a
changed numeric value. A user can challenge a cited claim by uploading a newer
version of that same Source and selecting the exact corrective passage. A
verified wrong Outcome can initiate the same path when its observed value
matches the replacement passage; an outcome mismatch alone does not establish
that the original reasoning was wrong. Unsupported, stale, or unrelated
evidence remains disputed.

The workspace-local `workspace_evidence_guard` suppresses a confirmed obsolete
Source Region in future factual retrieval. Its next version activates only when
the corrected case and two prepared synthetic retrieval cases (parking cost and
library hours) pass. A failed evaluation leaves the prior version active. This
is a narrow retrieval check, not evidence of general accuracy across domains.
The original Decision Record keeps its learner version and answer. Correction
records store Source Region identifiers without copying private passage text;
deleting the Source removes those correction records. Policy, spreadsheet, and
visual claim corrections are outside this learner's current scope.

## Private data controls

The workspace offers JSON exports for a Source (including all file versions), a
Session (including its Decision Records), and each Decision Record's versioned
audit. Signed-in owners can delete Sources, Sessions, and Decision Records. Before
Source deletion, `GET /api/sources/{id}/deletion-impact` names affected Decision
Records. Deleting a Source removes all versions, extracted regions, selections,
and related outcome reports. Affected Decision Records remain available with an
explicit evidence gap. Their saved narrative and graph are redacted because they
may quote the deleted Source; no citation to that Source remains clickable.
