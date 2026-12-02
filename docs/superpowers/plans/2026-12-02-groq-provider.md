# Groq Provider Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [x]`) syntax for tracking.

**Goal:** Add an optional Groq text and vision candidate path without treating a model assertion as verified evidence.

**Architecture:** The server reads `GROQ_API_KEY` at request time and sends the question and bounded selected evidence to Groq's chat completions endpoint. A model response is a Candidate Claim: exact full-region quotes are checked against stored Source Regions and shown provisionally, since string equality does not prove relevance. Image observations are also provisional and linked to the whole-image region. Existing deterministic policy and spreadsheet decisions stay authoritative.

**Tech Stack:** Python 3.9 standard library HTTP client, SQLite Decision Records, current in-process HTTP behavior tests, Groq `openai/gpt-oss-120b` for text and `qwen/qwen3.8-27b` for images.

**Spec:** `.scratch/trustchain-ai/spec.md`, `.scratch/reasoning-engine/spec.md`, `.scratch/trustchain-ai/design.md`.

## Global Constraints

- Never put a credential in source, tests, logs, responses, or Decision Records.
- Send only selected bounded regions or a selected image; make external transmission visible in the UI.
- Model output is untrusted. Unsupported quotes, IDs, rule interpretations, or visual claims cannot create a verified Decision.
- Missing key, network errors, and malformed model output preserve a useful, source-grounded fallback or an explicit abstention.

## Review Focus

- A forged model region ID or paraphrased quote is blocked.
- Conflicting selected passages cannot be bypassed by model selection.
- A visual interpretation shows the source image and provisional status, without a numerical Confidence Score.
- A provider failure cannot leak a key or create an unsupported answer.
- Another user's Source cannot enter a model request or be cited.

### Task 1: Provider boundary

**Files:** Create `trustchain/groq_provider.py`; test through `tests/test_groq_flow.py` using a fake external response.

**Interfaces:** `available() -> bool`; `candidate_for_text(question, regions) -> dict`; `candidate_for_image(question, image_bytes, mime, region_id) -> dict`; `GroqUnavailable` for transport or malformed responses.

- [x] Write a failing public API test with a configured dummy key and a fake Groq response.
- [x] Run it and confirm it fails for the missing provider path.
- [x] Implement a bounded REST request to `/openai/v1/chat/completions` using JSON mode and a timeout; validate response shape without logging secrets.
- [x] Run the focused test and commit.

### Task 2: Grounded text candidate

**Files:** Modify `trustchain/app.py`, `trustchain/audit.py` if needed; test `tests/test_groq_flow.py`.

**Interfaces:** Candidate supplies a selected `source_region_id` and an exact `quote`. Only a complete selected Region may be displayed as a provisional candidate with a graph `proposes` edge and frozen provider/model metadata.

- [x] Add a failing end-to-end test for a question the current lexical answerer misses but a selected Source directly answers.
- [x] Implement candidate validation and the existing proof gate; reject forged IDs, unsupported paraphrases, and material conflicts.
- [x] Verify deterministic policy and spreadsheet paths still pass; commit.

### Task 3: Provisional visual observation

**Files:** Modify `trustchain/app.py`, `trustchain/static/index.html`, `README.md`; test `tests/test_groq_flow.py`.

**Interfaces:** A vision response references a selected whole-image region and reports an observation as `indeterminate`/review-needed, with extraction method, viewer link, model version, and no numeric confidence.

- [x] Add a failing end-to-end test using a PNG and fake model response; assert the observation is inspectable but not marked verified.
- [x] Add failure tests for missing key and malformed response; implement the visual path and privacy notice.
- [x] Run the full suite, JS syntax check, diff check, then commit.

## Execution note

The existing product spec and user's Groq provider choice authorize this implementation. Live calls require a replacement key set as `GROQ_API_KEY` and network access; the key pasted into chat is intentionally unused.

## Review rulings

- Whole-region equality prevents omission of a negation, but cannot establish relevance. Model-selected text stays provisional and has no satisfied proof obligation.
- Distinct selected passages cannot be reconciled by this model path, so the answer abstains and records their disagreement.
- Redirects are rejected before credentials or selected evidence can be forwarded to another origin.
- Local `.env` settings are read from the project root, while explicit environment variables override them; an empty environment key disables model calls during tests.

## Provider references

- Groq OpenAI compatibility: https://console.groq.com/docs/openai
- Groq local image data URLs and JSON mode: https://console.groq.com/docs/vision
