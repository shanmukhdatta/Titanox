"""Bounded document intake; worker emits provenance and never executes document content."""
from __future__ import annotations

import csv
import io
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import warnings
from zipfile import ZipFile

MAX_UPLOAD = 8 * 1024 * 1024
MAX_REGIONS = 1800
MAX_REGION = 5500
MAX_CHARS = 650_000
MAX_SHEETS = 10
MAX_PAGES = 32
EXTS = {".csv",".xlsx",".pdf",".docx",".png",".jpg",".jpeg",".txt",".md"}


class IntakeError(ValueError):
    pass


def _numberish(s):
    return bool(re.fullmatch(r"[+-]?\d+(?:\.\d+)?|\d{4}-\d{2}-\d{2}|true|false", s, re.I))


def lexical_value(raw, unit):
    val = str(raw).strip()
    if unit:
        if not re.fullmatch(r"[+-]?\d+(?:\.\d+)?", val):
            return None
        return val+" "+str(unit).strip()
    if _numberish(val) or (val.startswith('"') and val.endswith('"')):
        return val
    return json.dumps(val, ensure_ascii=False)


class Regions:
    def __init__(self):
        self.rows = []
        self.total = 0
        self.warnings = []

    def add(self, loc, text, quality="exact", statement=None, box=None):
        if not isinstance(text,str):
            text = str(text)
        text = text.strip()
        if not text and not statement:
            return
        # NULL, CR and control characters have no provenance-bearing content.
        text = "".join(c for c in text if c in "\t\n" or 32 <= ord(c) and not 0xD800 <= ord(c) <= 0xDFFF)
        self.total += len(text)
        if len(text) > MAX_REGION or len(self.rows) >= MAX_REGIONS or self.total > MAX_CHARS:
            raise IntakeError("Document text exceeds the safe extraction budget; split the source.")
        self.rows.append({"locator":loc,"text":text,"quality":quality,"statement":statement,"box":box})

    def data(self):
        if not self.rows:
            raise IntakeError("No readable source text was found.")
        return {"regions":self.rows,"warnings":self.warnings}


def _grid(rows,R,name):
    rows=iter(rows)
    try:
        first=next(rows)
    except StopIteration:
        return
    header=[str(x or "").strip().lower() for x in first]
    structured = ("field" in header or "key" in header) and "value" in header
    if structured and (header.count("value") != 1 or header.count("field")+header.count("key") != 1 or header.count("unit")>1):
        structured=False
        R.warnings.append(f"{name} has ambiguous field/value headers; no facts will be auto-grounded.")
    if header:
        R.add(f"{name} row 1", " | ".join(header), "schema" if structured else "exact")
    if structured:
        k = header.index("field") if "field" in header else header.index("key")
        v = header.index("value")
        u = header.index("unit") if "unit" in header else None
    for i,row in enumerate(rows,2):
        if i>MAX_REGIONS+1 or len(row)>96:
            raise IntakeError("Spreadsheet exceeds the row or column limit.")
        clean = ["" if x is None else str(x).strip() for x in row]
        if not any(clean):
            continue
        if structured and v<len(row) and k<len(row) and clean[k] and clean[v]:
            unit = clean[u] if u is not None and u<len(clean) else ""
            val=lexical_value(clean[v],unit)
            if val is not None:
                R.add(f"{name} row {i}, {column(k+1)}{i}:{column(v+1)}{i}"
                      + (f", {column(u+1)}{i}" if u is not None else ""),
                      " | ".join(clean),statement="FACT "+clean[k]+" = "+val)
                continue
            R.add(f"{name} row {i}", " | ".join(clean), "review")
        else:
            R.add(f"{name} row {i}"," | ".join(clean))


def column(n):
    s=""
    while n:
        n,r=divmod(n-1,26)
        s=chr(65+r)+s
    return s


def validate_zip(path):
    with ZipFile(path) as z:
        entries=z.infolist()
        if len(entries)>800 or sum(x.file_size for x in entries)>24*1024*1024:
            raise IntakeError("Office archive exceeds the expansion budget.")
        if any(x.flag_bits & 1 or x.file_size > 10*1024*1024 for x in entries):
            raise IntakeError("Unsupported encrypted or oversized Office member.")


def _ocr(path,R,label):
    if not shutil.which("tesseract"):
        raise IntakeError("OCR needs local Tesseract (English language data).")
    try:
        p=subprocess.run(["tesseract",str(path),"stdout","-l","eng","--psm","6","tsv"],
                          check=True,capture_output=True,text=True,timeout=7,
                          env=dict(os.environ,OMP_THREAD_LIMIT="1"))
    except (subprocess.SubprocessError, OSError) as ex:
        raise IntakeError("OCR failed or exceeded its time budget.") from ex
    groups={}
    for row in csv.DictReader(io.StringIO(p.stdout),delimiter="\t"):
        if not row.get("text") or not row["text"].strip() or row.get("level")!="5":
            continue
        k=tuple(row.get(x) for x in ("block_num","par_num","line_num"))
        groups.setdefault(k,[]).append(row)
    for idx,items in enumerate(groups.values(),1):
        xs=[int(x["left"]) for x in items]; ys=[int(x["top"]) for x in items]
        r=max(int(x["left"])+int(x["width"]) for x in items)
        b=max(int(x["top"])+int(x["height"]) for x in items)
        R.add(f"{label} OCR line {idx}"," ".join(x["text"].strip() for x in items),"review",
              box=[min(xs),min(ys),r,b])
    return bool(groups)


def collect(path,ext):
    R=Regions()
    if ext in {".txt",".md"}:
        for i,t in enumerate(path.read_text(encoding="utf-8-sig").splitlines(),1):
            R.add(f"line {i}",t)
    elif ext==".csv":
        with path.open(encoding="utf-8-sig",newline="") as f:
            _grid(csv.reader(f,strict=True),R,"CSV")
    elif ext==".xlsx":
        from openpyxl import load_workbook
        validate_zip(path)
        b=load_workbook(path,read_only=True,data_only=False,keep_links=False)
        try:
            if len(b.worksheets)>MAX_SHEETS:
                raise IntakeError("Workbook has too many sheets.")
            for sheet in b:
                # Dimensions are untrusted; row/cell iteration has its own limits.
                if (sheet.max_column or 0)>96 or (sheet.max_row or 0)>MAX_REGIONS:
                    raise IntakeError("Spreadsheet exceeds the row or column limit.")
                def grid():
                    for row in sheet.iter_rows():
                        if any(c.data_type=="f" for c in row):
                            raise IntakeError("Formula cells are not evaluated. Export a values-only copy.")
                        yield [c.value.isoformat() if hasattr(c.value,"isoformat") else c.value for c in row]
                _grid(grid(),R,f"sheet {sheet.title}")
        finally:
            b.close()
    elif ext==".docx":
        from docx import Document
        validate_zip(path)
        doc=Document(path)
        for i,p in enumerate(doc.paragraphs,1):
            for j,t in enumerate(p.text.splitlines(),1):
                R.add(f"paragraph {i}, line {j}",t)
        for i,tab in enumerate(doc.tables,1):
            _grid(([c.text for c in row.cells] for row in tab.rows),R,f"table {i}")
    elif ext==".pdf":
        from pypdf import PdfReader
        b=PdfReader(path,strict=True)
        if b.is_encrypted or len(b.pages)>MAX_PAGES:
            raise IntakeError("Encrypted or oversized PDF; provide an unlocked PDF of up to 32 pages.")
        scanned=[]
        for i,page in enumerate(b.pages,1):
            txt=page.extract_text() or ""
            if not txt.strip():
                scanned.append(i)
            for j,t in enumerate(txt.splitlines(),1):
                R.add(f"page {i}, extracted line {j}",t)
        if scanned:
            if len(scanned)>3 or not shutil.which("pdftoppm"):
                raise IntakeError("Scanned PDF needs Poppler and at most three OCR pages; split it or supply text.")
            for i in scanned:
                dest=path.parent/f"ocr-{i}"
                try:
                    subprocess.run(["pdftoppm","-f",str(i),"-l",str(i),"-scale-to","1800","-singlefile",
                                    "-png",str(path),str(dest)],check=True,capture_output=True,timeout=6)
                except (subprocess.SubprocessError,OSError) as ex:
                    raise IntakeError("PDF page could not be rendered for OCR.") from ex
                if not _ocr(dest.with_suffix(".png"),R,f"page {i}"):
                    raise IntakeError(f"No readable OCR on page {i}; provide a readable copy.")
            R.warnings.append("Scanned pages use OCR. Review each material OCR extraction before relying on it.")
    else:
        from PIL import Image, ImageOps
        Image.MAX_IMAGE_PIXELS=12_000_000
        with warnings.catch_warnings():
            warnings.simplefilter("error",Image.DecompressionBombWarning)
            with Image.open(path) as im:
                expected="PNG" if ext==".png" else "JPEG"
                if im.format!=expected or getattr(im,"n_frames",1)!=1 or im.width*im.height>12_000_000:
                    raise IntakeError("Image format does not match the extension or exceeds 12 megapixels.")
                im.load()
                copy=ImageOps.exif_transpose(im).convert("RGB")
                copy.thumbnail((2100,2100))
                png=path.parent/"ocr.png"
                copy.save(png)
                size=list(copy.size)
        if not _ocr(png,R,f"image ({size[0]}×{size[1]} OCR pixels)"):
            raise IntakeError("No readable OCR text. Charts and diagrams are not interpreted automatically.")
        R.warnings.append("English OCR only. Boxes use the oriented/resized OCR canvas; confirm material text.")
    return R.data()


def extract(filename,raw):
    ext=Path(filename).suffix.lower()
    if ext not in EXTS:
        raise IntakeError("Use PDF, DOCX, CSV, XLSX, PNG, JPEG, TXT or MD.")
    if not 1<=len(raw)<=MAX_UPLOAD:
        raise IntakeError("Upload must be nonempty and at most 8 MiB.")
    with tempfile.TemporaryDirectory(prefix="titanox-source-") as t:
        p=Path(t)/("input"+ext)
        p.write_bytes(raw)
        # New interpreter: no app process memory, no remote service, finite wall time.
        try:
            run=subprocess.run([sys.executable,"-m","titanox.extract",str(p),ext],
                               capture_output=True,text=True,timeout=35,
                               env={k:v for k,v in os.environ.items() if k in
                                    {"PATH","HOME","LANG","LC_ALL","SYSTEMROOT","PYTHONPATH","TESSDATA_PREFIX","VIRTUAL_ENV"}})
        except (subprocess.TimeoutExpired,OSError) as e:
            raise IntakeError("The parser could not finish within its resource budget.") from e
    if run.returncode or len(run.stdout.encode())>5_000_000:
        raise IntakeError("The file could not be parsed within safety limits.")
    try:
        result=json.loads(run.stdout)
    except ValueError as ex:
        raise IntakeError("The parser returned an invalid result.") from ex
    if "error" in result:
        raise IntakeError(result["error"])
    return result


if __name__=="__main__":
    try:
        try:
            import resource
            resource.setrlimit(resource.RLIMIT_CPU,(27,30))
            if sys.platform.startswith("linux"):
                resource.setrlimit(resource.RLIMIT_AS,(850*1024*1024,850*1024*1024))
            resource.setrlimit(resource.RLIMIT_FSIZE,(30*1024*1024,30*1024*1024))
        except (ImportError,OSError,ValueError):
            pass
        print(json.dumps(collect(Path(sys.argv[1]),sys.argv[2]),ensure_ascii=True))
    except IntakeError as e:
        print(json.dumps({"error":str(e)}))
    except Exception:
        print(json.dumps({"error":"Malformed, unsupported or unreadable document."}))
