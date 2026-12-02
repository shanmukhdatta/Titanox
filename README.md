# TrustChain AI

This repository contains an offline-first slice of the private decision workspace. It supports account creation, sign-in, private sessions, selectable-text PDF upload, source selection, and a cited quotation answer. A decision record preserves the selected source versions, used passage, and a minimal operational Evidence Graph. The citation opens the original PDF at its page.

The PDF answerer quotes a relevant passage selected by word overlap. For DOCX policy decisions, the app extracts WordprocessingML paragraphs and checks one bounded, complete rule form against an application passage. For example, `Approve applications when annual income is at least 50000 USD; otherwise reject.` and `Annual income: 62000 USD.` produce a cited approval with a graph proof path. The grammar also accepts `at most`, `greater than`, and `less than`, with a matching field and unit. Other policy wording, multiple rules, missing inputs, and contradictory inputs cannot establish an outcome; the decision states the uncertainty. This is a narrow executable grammar, not general natural-language policy interpretation. Scanned PDFs need OCR and are rejected explicitly. PDF extraction uses macOS PDFKit through a Swift helper, so this slice requires macOS and Swift in addition to Python.

Run with Python 3.9 or newer, with no third-party Python packages:

```sh
python3 -m trustchain.app --host 127.0.0.1 --port 8000 --db trustchain.sqlite3
```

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
Source extraction happens separately during upload. The background thread is
process-local, so a process crash may leave
an active run without a terminal event. Worker recovery and finer progress
stages require a durable queue and a decomposed answer pipeline.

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

## Private data controls

The workspace offers JSON exports for a Source (including all file versions), a
Session (including its Decision Records), and each Decision Record's versioned
audit. Signed-in owners can delete Sources, Sessions, and Decision Records. Before
Source deletion, `GET /api/sources/{id}/deletion-impact` names affected Decision
Records. Deleting a Source removes all versions, extracted regions, selections,
and related outcome reports. Affected Decision Records remain available with an
explicit evidence gap. Their saved narrative and graph are redacted because they
may quote the deleted Source; no citation to that Source remains clickable.
