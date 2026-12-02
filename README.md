# TrustChain AI

This repository contains an offline-first slice of the private decision workspace. It supports account creation, sign-in, private sessions, selectable-text PDF upload, source selection, and a cited quotation answer. A decision record preserves the selected source versions, used passage, and a minimal operational Evidence Graph. The citation opens the original PDF at its page.

The answerer currently quotes a relevant passage selected by word overlap; it does not infer policy outcomes or provide model-written synthesis. If no selected passage overlaps the question, it requests more evidence. Scanned PDFs need OCR and are rejected explicitly. PDF extraction uses macOS PDFKit through a Swift helper, so this slice requires macOS and Swift in addition to Python.

Run with Python 3.9 or newer, with no third-party Python packages:

```sh
python3 -m trustchain.app --host 127.0.0.1 --port 8000 --db trustchain.sqlite3
```

Open <http://127.0.0.1:8000>. Keep the database file private. To run the behavior test:

```sh
python3 -m unittest discover -s tests -v
```

The test exercises HTTP request and response handling through an in-process transport because the development sandbox does not permit local socket binding.
