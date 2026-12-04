"""Immutable source revisions and comparisons of recorded decisions."""

import base64
import binascii
import json
import secrets
from datetime import datetime, timezone

from trustchain.evidence import extract_pdf, regions
from trustchain.policy import extract_docx
from trustchain import spreadsheet, visual


FIELDS = ("title", "issuer", "date", "role", "applicability")


def now():
    return datetime.now(timezone.utc).isoformat()


def initialize(db):
    db.execute("""CREATE TABLE IF NOT EXISTS source_version_details (
        version_id TEXT PRIMARY KEY, filename TEXT NOT NULL, metadata_json TEXT NOT NULL
    )""")


def metadata_for(db, version_id, fallback_filename=""):
    row = db.execute("SELECT metadata_json FROM source_version_details WHERE version_id = ?", (version_id,)).fetchone()
    if row:
        return json.loads(row["metadata_json"])
    return {"title": fallback_filename, "issuer": "", "date": "", "role": "", "applicability": ""}


def details(db, version_id, filename, metadata):
    db.execute("INSERT INTO source_version_details VALUES (?, ?, ?)",
               (version_id, filename, json.dumps(metadata)))


def validate_metadata(data, previous):
    if not isinstance(data, dict) or not data or any(key not in FIELDS for key in data):
        raise ValueError("Provide source title, issuer, date, role, or applicability")
    result = dict(previous)
    for field in FIELDS:
        if field in data:
            value = data[field]
            if not isinstance(value, str) or len(value) > 300:
                raise ValueError(f"Invalid {field}")
            result[field] = value.strip()
    return result


def current(db, user_id, source_id):
    return db.execute("""SELECT s.id AS source_id, s.filename AS original_filename,
                              v.id AS version_id, v.content, v.page_count, v.extraction_method,
                              d.filename AS version_filename
                       FROM sources s JOIN source_versions v ON v.source_id = s.id
                       LEFT JOIN source_version_details d ON d.version_id = v.id
                       WHERE s.id = ? AND s.user_id = ?
                       ORDER BY v.rowid DESC LIMIT 1""", (source_id, user_id)).fetchone()


def latest_rows(db, user_id):
    return db.execute("""SELECT s.id, COALESCE(d.filename, s.filename) AS filename,
                              v.id AS version_id, v.page_count, v.extraction_method,
                              s.created_at, d.metadata_json,
                              (SELECT width FROM image_regions i JOIN source_regions r ON r.id = i.region_id
                               WHERE r.source_version_id = v.id LIMIT 1) AS image_width,
                              (SELECT height FROM image_regions i JOIN source_regions r ON r.id = i.region_id
                               WHERE r.source_version_id = v.id LIMIT 1) AS image_height
                       FROM sources s JOIN source_versions v ON v.source_id = s.id
                       LEFT JOIN source_version_details d ON d.version_id = v.id
                       WHERE s.user_id = ? AND v.rowid = (
                           SELECT MAX(v2.rowid) FROM source_versions v2 WHERE v2.source_id = s.id)
                       ORDER BY s.created_at DESC, s.id DESC""", (user_id,)).fetchall()


def list_versions(db, user_id, source_id):
    if not current(db, user_id, source_id):
        return None
    rows = db.execute("""SELECT v.id AS version_id, v.page_count, v.extraction_method,
                              v.created_at, COALESCE(d.filename, s.filename) AS filename,
                              d.metadata_json
                       FROM source_versions v JOIN sources s ON s.id = v.source_id
                       LEFT JOIN source_version_details d ON d.version_id = v.id
                       WHERE s.id = ? AND s.user_id = ? ORDER BY v.rowid""",
                      (source_id, user_id)).fetchall()
    return [{"version_id": row["version_id"], "filename": row["filename"],
             "page_count": row["page_count"], "extraction_method": row["extraction_method"],
             "created_at": row["created_at"],
             "metadata": metadata_for(db, row["version_id"], row["filename"])} for row in rows]


def add_metadata_version(db, user_id, source_id, updates):
    previous = current(db, user_id, source_id)
    if not previous:
        return None
    metadata = validate_metadata(updates, metadata_for(db, previous["version_id"], previous["original_filename"]))
    version_id = secrets.token_hex(16)
    db.execute("INSERT INTO source_versions VALUES (?, ?, ?, ?, ?, ?, ?)",
               (version_id, source_id, user_id, previous["content"], previous["page_count"],
                previous["extraction_method"], now()))
    for region in db.execute("""SELECT r.*, c.sheet, c.cell, i.width AS image_width, i.height AS image_height FROM source_regions r
                                LEFT JOIN spreadsheet_cells c ON c.region_id = r.id
                                LEFT JOIN image_regions i ON i.region_id = r.id
                                WHERE r.source_version_id = ?""", (previous["version_id"],)).fetchall():
        region_id = secrets.token_hex(16)
        db.execute("INSERT INTO source_regions VALUES (?, ?, ?, ?, ?, ?)",
                   (region_id, version_id, region["page"], region["start_offset"], region["end_offset"], region["text"]))
        if region["cell"]:
            db.execute("INSERT INTO spreadsheet_cells VALUES (?, ?, ?)", (region_id, region["sheet"], region["cell"]))
        if region["image_width"] is not None:
            db.execute("INSERT INTO image_regions VALUES (?, ?, ?)",
                       (region_id, region["image_width"], region["image_height"]))
    details(db, version_id, previous["version_filename"] or previous["original_filename"], metadata)
    return version_id


def parse_pdf(filename, encoded):
    if not isinstance(filename, str) or not filename.lower().endswith(".pdf") or len(filename) > 255 or not isinstance(encoded, str):
        raise ValueError("Upload a PDF file")
    try:
        content = base64.b64decode(encoded, validate=True)
        if len(content) > 5_000_000 or not content.startswith(b"%PDF-"):
            raise ValueError()
        pages = extract_pdf(content)
    except (ValueError, binascii.Error, OSError, TimeoutError) as exc:
        raise ValueError("PDF could not be extracted; upload a selectable-text PDF") from exc
    return content, pages


def replace_file(db, user_id, source_id, filename, encoded):
    previous = current(db, user_id, source_id)
    if not previous:
        return None
    if not isinstance(filename, str) or len(filename) > 255 or not filename.lower().endswith((".pdf", ".docx", ".csv", ".xlsx", ".png", ".jpg", ".jpeg")) or not isinstance(encoded, str):
        raise ValueError("Upload a PDF, DOCX, CSV, XLSX, PNG, or JPEG file")
    is_docx = filename.lower().endswith(".docx")
    is_sheet = filename.lower().endswith((".csv", ".xlsx"))
    is_visual = visual.is_image(filename)
    if is_docx or is_sheet or is_visual:
        try:
            content = base64.b64decode(encoded, validate=True)
            if len(content) > 5_000_000 or (filename.lower().endswith((".docx", ".xlsx")) and not content.startswith(b"PK")):
                raise ValueError()
            dimensions = visual.decode(filename, content) if is_visual else None
            pages = ([{"page": 1, "text": ""}] if is_visual else
                     spreadsheet.extract(filename, content) if is_sheet else extract_docx(content))
        except (ValueError, binascii.Error, OSError, TimeoutError) as exc:
            detail = str(exc) if (is_sheet or is_visual) and isinstance(exc, ValueError) else "upload a readable supported file"
            raise ValueError("Source could not be extracted: " + detail) from exc
    else:
        content, pages = parse_pdf(filename, encoded)
    version_id = secrets.token_hex(16)
    db.execute("INSERT INTO source_versions VALUES (?, ?, ?, ?, ?, ?, ?)",
               (version_id, source_id, user_id, content, len(pages),
                visual.METHOD if is_visual else "CSV UTF-8 cells" if filename.lower().endswith('.csv') else "OOXML cells" if is_sheet else "WordprocessingML paragraphs" if is_docx else "PDFKit selectable text", now()))
    for region in (pages if is_docx or is_sheet or is_visual else regions(pages)):
        region_id = secrets.token_hex(16)
        db.execute("INSERT INTO source_regions VALUES (?, ?, ?, ?, ?, ?)",
                   (region_id, version_id, region["row"] if is_sheet else region["paragraph" if is_docx else "page"],
                    region.get("start", 0), region.get("end", len(region["text"])), region["text"]))
        if is_sheet:
            db.execute("INSERT INTO spreadsheet_cells VALUES (?, ?, ?)", (region_id, region["sheet"], region["cell"]))
        if is_visual:
            db.execute("INSERT INTO image_regions VALUES (?, ?, ?)", (region_id, *dimensions))
    details(db, version_id, filename, metadata_for(db, previous["version_id"], previous["original_filename"]))
    return version_id


def selected_sources(db, version_ids):
    result = []
    for version_id in version_ids:
        row = db.execute("""SELECT s.id AS source_id, s.filename AS original_filename,
                                  COALESCE(d.filename, s.filename) AS filename
                           FROM source_versions v JOIN sources s ON s.id = v.source_id
                           LEFT JOIN source_version_details d ON d.version_id = v.id
                           WHERE v.id = ?""", (version_id,)).fetchone()
        if row:
            result.append({"source_id": row["source_id"], "source_version_id": version_id,
                           "filename": row["filename"],
                           "metadata": metadata_for(db, version_id, row["original_filename"])})
    return result


def compare(earlier, later):
    before = {source["source_id"]: source for source in earlier.get("selected_sources", [])}
    after = {source["source_id"]: source for source in later.get("selected_sources", [])}
    changes = []
    for source_id in sorted(before.keys() | after.keys()):
        old, new = before.get(source_id), after.get(source_id)
        if old != new:
            changes.append({"source_id": source_id,
                            "from_version_id": old["source_version_id"] if old else None,
                            "to_version_id": new["source_version_id"] if new else None,
                            "from_metadata": old["metadata"] if old else None,
                            "to_metadata": new["metadata"] if new else None})
    return {"earlier": earlier, "later": later, "source_changes": changes,
            "answer_changed": earlier.get("answer") != later.get("answer")}
