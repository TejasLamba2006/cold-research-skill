#!/usr/bin/env python3
"""Lint a cold-email draft. Exit 0 = clean, 1 = problems printed.

Draft file format:
    Subject: <subject>

    <body>

Usage: draft_lint.py draft.txt --company "Acme" [--dossier dossiers/acme.json]
"""
import argparse
import json
import re
import sys

MAX_BODY_WORDS = 100
MAX_SUBJECT_CHARS = 35
MAX_PARAGRAPHS = 5
BANNED = [
    "passionate", "impressed", "love what you", "excited to", "opportunity",
    "synergy", "leverage", "i hope this finds you", "reaching out", "any open position",
    "game-changing", "cutting-edge", "innovative",
]
BANNED_SUBJECT = ["application", "opportunity", "request", "tejas"]


def lint(text: str, company: str, dossier: dict | None) -> list[str]:
    problems = []
    m = re.match(r"\s*Subject:\s*(.+?)\s*\n\s*\n(.*)", text, re.S)
    if not m:
        return ["format: expected 'Subject: ...' then a blank line then the body"]
    subject, body = m.group(1), m.group(2).strip()
    low_body, low_subject = body.lower(), subject.lower()

    if len(subject) > MAX_SUBJECT_CHARS:
        problems.append(f"subject: {len(subject)} chars, max {MAX_SUBJECT_CHARS}")
    for w in BANNED_SUBJECT:
        if w in low_subject:
            problems.append(f"subject: contains '{w}'")
    words = len(body.split())
    if words > MAX_BODY_WORDS:
        problems.append(f"body: {words} words, max {MAX_BODY_WORDS}")
    if len([p for p in re.split(r"\n\s*\n", body) if p.strip()]) > MAX_PARAGRAPHS:
        problems.append(f"body: more than {MAX_PARAGRAPHS} paragraphs")
    for phrase in BANNED:
        if phrase in low_body:
            problems.append(f"body: banned phrase '{phrase}'")
    if "\u2014" in text or "\u2013" in text:
        problems.append("text: contains an em or en dash")
    if re.search(r"\[[^\]]*\]|\{\{|\}\}|\bTODO\b|\bXXX\b", text):
        problems.append("text: leftover placeholder")
    if company.lower() not in low_body:
        problems.append(f"body: never names the company '{company}'")
    if not re.search(r"\d", body):
        problems.append("body: no number (proof should be quantified)")
    if len(re.findall(r"https?://|\b\w+\.(?:com|dev|io|ai|app)\b", body)) > 2:
        problems.append("body: more than 2 links")

    if dossier is not None:
        for f in dossier.get("facts", []):
            if not f.get("source", "").startswith("http"):
                problems.append(f"dossier: fact without source URL: {f.get('fact', '')[:60]}")
    return problems


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("draft")
    ap.add_argument("--company", required=True)
    ap.add_argument("--dossier")
    a = ap.parse_args()
    with open(a.draft, encoding="utf-8") as fh:
        text = fh.read()
    dossier = None
    if a.dossier:
        with open(a.dossier, encoding="utf-8") as fh:
            dossier = json.load(fh)
    problems = lint(text, a.company, dossier)
    for p in problems:
        print("FAIL", p)
    if not problems:
        print("ok")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
