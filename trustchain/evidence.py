"""Selectable PDF extraction and a deliberately narrow quotation answerer."""

import json
import os
import re
import subprocess
import tempfile
from pathlib import Path


PDF_HELPER = Path(__file__).with_name("pdf_extract.swift")
STOPWORDS = {"a", "an", "and", "are", "can", "does", "for", "from", "how", "i", "in", "is", "of", "on", "the", "to", "what", "when", "where", "which", "who", "why"}


def extract_pdf(data):
    with tempfile.TemporaryDirectory() as directory:
        path = Path(directory) / "source.pdf"
        path.write_bytes(data)
        env = os.environ.copy()
        env["CLANG_MODULE_CACHE_PATH"] = "/private/tmp/tc-clang-cache"
        env["SWIFT_MODULE_CACHE_PATH"] = "/private/tmp/tc-swift-cache"
        result = subprocess.run(["swift", str(PDF_HELPER), str(path)], capture_output=True,
                                text=True, env=env, timeout=30)
        if result.returncode:
            raise ValueError("PDF could not be read")
        pages = json.loads(result.stdout)
        if not any(page["text"].strip() for page in pages):
            raise ValueError("PDF has no selectable text")
        return pages


def regions(pages):
    for page in pages:
        text = page["text"]
        for match in re.finditer(r"[^.!?\n]+[.!?]?", text):
            passage = match.group().strip()
            if passage:
                yield {"page": page["page"], "start": match.start(),
                       "end": match.end(), "text": passage}


def search_regions(question, graph, excluded_region_ids=()):
    """Return all overlapping Source Regions, ordered by question-term overlap."""
    terms = set(re.findall(r"[a-z0-9]+", question.lower())) - STOPWORDS
    scored = []
    for node in graph["nodes"]:
        if node["type"] != "source_region" or node["id"] in excluded_region_ids:
            continue
        words = set(re.findall(r"[a-z0-9]+", node["text"].lower())) - STOPWORDS
        score = len(terms & words)
        if score:
            scored.append((score, node))
    return [node for _, node in sorted(scored, key=lambda item: -item[0])]


def choose_region(question, graph):
    """Retrieve through the graph's Source Region nodes; no source-free claims."""
    matches = search_regions(question, graph)
    return matches[0] if matches else None


def quote_answer(region):
    """Model seam: future answerer may propose claims, which must be grounded."""
    return f'The selected document states: “{region["text"]}”'
