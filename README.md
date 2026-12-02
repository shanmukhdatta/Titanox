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
