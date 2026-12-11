#!/usr/bin/env python3
"""Redact public-facing location, payment-method and rate disclosures from documents.

The source portfolio remains unchanged. This gate operates only on public
Markdown/text, DOCX and PDF artifacts in the current branch.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import fitz
from docx import Document

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "reports" / "public-privacy-audit.json"

LOCATION_RE = re.compile(
    r"(?i)\\b(?:iran|iranian|tabriz|east\\s+azerbaijan(?:\\s+province)?|"
    r"iran[- ]resident|iran[- ]based|resident\\s+in\\s+iran|based\\s+in\\s+iran)\\b"
)
PAYMENT_RE = re.compile(
    r"(?i)\\b(?:USDT|Tether|TronLink)\\b|"
    r"\\bTRON\\s+(?:TRC20|network|wallet)\\b|"
    r"\\bcrypto(?:currency)?\\s+(?:payment|settlement|asset)\\b|"
    r"\\bonly\\s+payment\\s+asset\\b"
)
PRICE_RE = re.compile(
    r"(?i)(?:\\b(?:USD|US\\$)\\s*\\$?\\s*\\d[\\d,]*(?:\\.\\d+)?"
    r"(?:\\s*(?:-|–|—|to)\\s*\\$?\\d[\\d,]*(?:\\.\\d+)?)?"
    r"(?:\\s*(?:/\\s*h|per\\s+hour|hourly))?|"
    r"\\$\\s?\\d[\\d,]*(?:\\.\\d+)?"
    r"(?:\\s*(?:-|–|—|to)\\s*\\$?\\d[\\d,]*(?:\\.\\d+)?)?"
    r"(?:\\s*(?:/\\s*h|per\\s+hour|hourly))?)"
)
SENSITIVE_RE = re.compile(
    rf"(?:{LOCATION_RE.pattern})|(?:{PAYMENT_RE.pattern})|(?:{PRICE_RE.pattern})",
    re.IGNORECASE,
)

def classify_replacement(value: str) -> str:
    location = bool(LOCATION_RE.search(value))
    payment = bool(PAYMENT_RE.search(value))
    price = bool(PRICE_RE.search(value))
    if location and (payment or price):
        return "Remote collaboration; legal and transaction eligibility is reviewed before engagement."
    if location:
        return "Remote, written-first collaboration."
    if payment:
        return "Payment terms are subject to legal and provider eligibility review."
    if price:
        return "Quote after written scope."
    return "Commercial and legal terms are agreed in writing after review."

def sanitize_text_file(path: Path) -> bool:
    original = path.read_text(encoding="utf-8", errors="replace")
    lines = original.splitlines()
    changed = False
    output = []
    for line in lines:
        if SENSITIVE_RE.search(line):
            output.append(classify_replacement(line))
            changed = True
        else:
            output.append(line)
    if changed:
        path.write_text("\n".join(output) + ("\n" if original.endswith("\n") else ""), encoding="utf-8")
    return changed

def iter_docx_paragraphs(doc):
    for p in doc.paragraphs:
        yield p
    def walk_table(table):
        for row in table.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    yield p
                for nested in cell.tables:
                    yield from walk_table(nested)
    for table in doc.tables:
        yield from walk_table(table)
    for section in doc.sections:
        for part in (section.header, section.footer, section.first_page_header,
                     section.first_page_footer, section.even_page_header,
                     section.even_page_footer):
            for p in part.paragraphs:
                yield p
            for table in part.tables:
                yield from walk_table(table)

def sanitize_docx(path: Path) -> bool:
    doc = Document(path)
    changed = False
    seen = set()
    for paragraph in iter_docx_paragraphs(doc):
        if id(paragraph._p) in seen:
            continue
        seen.add(id(paragraph._p))
        value = paragraph.text
        if value and SENSITIVE_RE.search(value):
            paragraph.text = classify_replacement(value)
            changed = True
    if changed:
        doc.save(path)
    return changed

def sanitize_pdf(path: Path) -> bool:
    doc = fitz.open(path)
    changed = False
    for page in doc:
        redactions = []
        data = page.get_text("dict")
        for block in data.get("blocks", []):
            for line in block.get("lines", []):
                value = "".join(span.get("text", "") for span in line.get("spans", []))
                if value and SENSITIVE_RE.search(value):
                    rect = fitz.Rect(line["bbox"])
                    rect = rect & page.rect
                    if rect.is_empty:
                        continue
                    redactions.append((rect, classify_replacement(value)))
                    page.add_redact_annot(rect, fill=(1, 1, 1), cross_out=False)
                    changed = True
        if redactions:
            page.apply_redactions()
            for rect, replacement in redactions:
                if rect.width < 90 or rect.height < 6:
                    continue
                # A short replacement preserves context without reintroducing details.
                for size in (6.0, 5.0, 4.0):
                    remaining = page.insert_textbox(
                        rect, replacement, fontsize=size, fontname="helv",
                        color=(0, 0, 0), overlay=True
                    )
                    if remaining >= 0:
                        break
    if changed:
        temp = path.with_suffix(path.suffix + ".tmp")
        doc.save(temp, garbage=4, deflate=True, clean=True)
        doc.close()
        temp.replace(path)
        return True
    doc.close()
    return False

def extract_docx_text(path: Path) -> str:
    doc = Document(path)
    chunks = [p.text for p in iter_docx_paragraphs(doc)]
    return "\n".join(chunks)

def main() -> None:
    changed_files = []
    scan_files = []
    remaining = []
    for path in ROOT.rglob("*"):
        if not path.is_file() or ".git" in path.parts or path == Path(__file__) or path == REPORT:
            continue
        suffix = path.suffix.lower()
        changed = False
        try:
            if suffix in {".md", ".txt"}:
                changed = sanitize_text_file(path)
                text_value = path.read_text(encoding="utf-8", errors="replace")
            elif suffix == ".docx":
                changed = sanitize_docx(path)
                text_value = extract_docx_text(path)
            elif suffix == ".pdf":
                changed = sanitize_pdf(path)
                with fitz.open(path) as pdf:
                    text_value = "\n".join(page.get_text() for page in pdf)
            else:
                continue
        except Exception as exc:
            remaining.append({"path": path.relative_to(ROOT).as_posix(), "error": str(exc)})
            continue
        rel = path.relative_to(ROOT).as_posix()
        scan_files.append(rel)
        if changed:
            changed_files.append(rel)
        if SENSITIVE_RE.search(text_value):
            remaining.append({"path": rel, "error": "sensitive public disclosure remains after redaction"})

    REPORT.parent.mkdir(parents=True, exist_ok=True)
    report = {
        "status": "PASS" if not remaining else "BLOCKED",
        "scanned_files": len(scan_files),
        "redacted_files": sorted(changed_files),
        "remaining_findings": remaining,
        "sha256": {
            rel: hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()
            for rel in sorted(scan_files)
        },
    }
    REPORT.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "status": report["status"],
        "scanned_files": report["scanned_files"],
        "redacted_files": len(changed_files),
        "remaining_findings": len(remaining),
        "report": REPORT.relative_to(ROOT).as_posix(),
    }))
    if remaining:
        for item in remaining:
            print("BLOCKED:", item)
        raise SystemExit(1)

if __name__ == "__main__":
    main()
