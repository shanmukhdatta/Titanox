# TrustChain AI

This repository contains an offline-first first slice of the private decision workspace. It supports account creation, sign-in, asking a question without sources, receiving a request for evidence, and reopening private Sessions. It does not yet answer questions or accept sources.

Run with Python 3.9 or newer, with no third-party packages:

```sh
python3 -m trustchain.app --host 127.0.0.1 --port 8000 --db trustchain.sqlite3
```

Open <http://127.0.0.1:8000>. Keep the database file private. To run the behavior test:

```sh
python3 -m unittest discover -s tests -v
```

The test exercises HTTP request and response handling through an in-process transport because the development sandbox does not permit local socket binding.
