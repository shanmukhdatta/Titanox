# Titanox

A local workspace for checking decisions against records and rules. Titanox shows which source versions were selected, which evidence supported or opposed each fact, which rules passed, and where human review is still needed. It never executes the decision.

## Start on your Mac

Requires Python 3.11 or 3.12. This release runs on your machine and needs no account, API key or GPU.

    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install -r requirements.txt
    python -m titanox

Open **http://127.0.0.1:8765**. Start with a fictional **Training grant** or **Transmitter calibration** example, then create your own workspace. Try supporting, insufficient, failing, and conflicting records.

For OCR on images and scanned PDF pages, run **brew install tesseract poppler** if needed. On Debian/Ubuntu the corresponding packages are tesseract-ocr (English data) and poppler-utils. Text PDF, CSV, XLSX, DOCX and text input work without OCR. The database defaults to ~/.titanox/workspace.sqlite3; select a different file with the --db option.

## First real case

1. Create a workspace. Import a case CSV with columns **field,value,unit**, e.g. **case.hours,93,h**.
2. Save **RULE training: case.hours >= 80 h** as a plain-text file and upload it with the **Policy** role.
3. Select both sources and evaluate. Open the rule check or citation to see where the result came from; export the decision as JSON or Markdown.
4. For prose or OCR, use **Inspect → Review / map** to attest a typed statement against an exact citation, or explicitly mark a whole region nonmaterial. Unreviewed text in a selected evidence or policy source blocks a clean release.
5. For later feedback, record a typed expected outcome and a field such as **case.actual** before evaluation. Later import an **Outcome** source containing **FACT case.actual = "compliant"** and compare it from decision history.

Use a case-specific key per subject, period and quantity. Titanox does not infer unit conversion, source authority, policy precedence, or whether two sources concern the same entity. [Full rule and runbook](docs/local-v1.md).

### Optional local AI

An already-installed local Ollama model can propose fact or rule mappings for one region at a time. Start with **python -m titanox --ollama-model MODEL_NAME**. Model suggestions are off by default, use the local Ollama endpoint, and never enter a decision without explicit human review. The deterministic path doesn't need a model. Use a local model and keep Ollama cloud features off if your documents require offline processing.

## Verification

    python -m pip install -r requirements-dev.txt
    python -m unittest discover -s tests -p 'test_*.py' -v
    python scripts/check_planning.py
    python -m unittest discover -s scripts -p 'test_check_planning.py' -v

Optional real-browser test:

    python -m pip install playwright
    python -m playwright install chromium
    python tests/browser_smoke.py

Set TITANOX_TEST_CHROMIUM only to specify a known working executable.

## Scope and safety

This is the first runnable local release from the fresh scaffold, not the archived prototype. It covers local intake, source versioning, rule checks, evidence and outcome workflows, and explicitly abstains outside its supported rules. It is **single-user and loopback-only**. Don't expose its port, proxy it to a network, or use it as a multi-tenant service. It is not a calibrated confidence system, independent source authenticator, or autonomous decision-maker. OCR does not perform general chart, diagram or handwriting reasoning. No paid services or public deployment were configured.

The product design and approval ledger remain separate: [Architecture](ARCHITECTURE.md), [objective register](OBJECTIVES.md), [status](PROGRESS.md), [design](TITANOX_DESIGN.md), [fresh-start history](docs/fresh-start.md). The formal ledger remains **0/18 independently approved**; local implementation tests do not confer approval or complete the larger research design.
