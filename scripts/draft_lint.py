#!/usr/bin/env python3
"""Lint a cold-email draft. Exit 0 = clean, 1 = problems printed.

Draft file format:
    Subject: <subject>

    <body>

Usage: draft_lint.py draft.txt --company "Acme" [--dossier dossiers/acme.json] [--siblings other.txt ...]

--siblings: other drafts to people at the same company. Fails if this draft shares an
opening sentence or too many 4-word phrases with any of them.
"""
import argparse
import json
import re
import statistics
import sys

MAX_BODY_WORDS = 115
MAX_SUBJECT_CHARS = 35
MAX_PARAGRAPHS = 5
MAX_NUMBERS = 3

# Brochure and sales words.
BANNED = [
    "passionate", "impressed", "love what you", "excited to", "opportunity",
    "synergy", "leverage", "i hope this finds you", "reaching out", "any open position",
    "game-changing", "cutting-edge", "innovative", "esteemed", "respected sir",
    "kindly", "delve",
]
# The "hard-hitting journalistic" register that reads as machine-written.
PUNCHY = [
    "the hard part", "the hard bit", "the real ", "the key ", "instead of",
    "rather than", "that's what", "which earned", "which got me", "here's the thing",
    "caught my eye", "made me smile", "fun problem", "felt familiar", "a side of",
]
MIN_BOLD, MAX_BOLD, MAX_BOLD_WORDS = 2, 3, 5
BANNED_SUBJECT = ["application", "opportunity", "request", "tejas"]
ADMISSION = r"\b(haven't|have not|never|not sure|still learning|not a |no experience|new to|don't know|learning on the job)\b"


def lint(text: str, company: str, dossier: dict | None, style: str = "default") -> list[str]:
    soham = style == "soham"
    problems = []
    m = re.match(r"\s*Subject:\s*(.+?)\s*\n\s*\n(.*)", text, re.S)
    if not m:
        return ["format: expected 'Subject: ...' then a blank line then the body"]
    subject, raw_body = m.group(1), m.group(2).strip()
    if "\\n" in raw_body or "\\n" in subject:
        problems.append("format: literal backslash-n in text; use real newlines (this shows as '\\n' in Gmail)")
    spans = re.findall(r"\*\*(.+?)\*\*", raw_body)
    body = raw_body.replace("**", "")
    low_body, low_subject = body.lower(), subject.lower()
    if not MIN_BOLD <= len(spans) <= MAX_BOLD:
        problems.append(f"bold: {len(spans)} bold spans, want {MIN_BOLD} to {MAX_BOLD} (who you are, proof, maybe the ask)")
    for s in spans:
        if len(s.split()) > MAX_BOLD_WORDS:
            problems.append(f"bold: span too long ({len(s.split())} words): {s[:40]}")

    if len(subject) > MAX_SUBJECT_CHARS:
        problems.append(f"subject: {len(subject)} chars, max {MAX_SUBJECT_CHARS}")
    for w in BANNED_SUBJECT:
        if w in low_subject:
            problems.append(f"subject: contains '{w}'")

    words = len(body.split())
    max_words = 200 if soham else MAX_BODY_WORDS
    if words > max_words:
        problems.append(f"body: {words} words, max {max_words}")
    max_paras = 8 if soham else MAX_PARAGRAPHS
    if len([p for p in re.split(r"\n\s*\n", body) if p.strip()]) > max_paras:
        problems.append(f"body: more than {max_paras} paragraphs")
    for phrase in BANNED + PUNCHY:
        if soham and phrase == "love what you":
            continue
        if phrase in low_body:
            problems.append(f"body: machine-sounding phrase '{phrase.strip()}'")
    if "\u2014" in text or "\u2013" in text:
        problems.append("text: contains an em or en dash")
    if re.search(r"\[[^\]]*\]|\{\{|\}\}|\bTODO\b|\bXXX\b", text):
        problems.append("text: leftover placeholder")
    if company.lower() not in low_body:
        problems.append(f"body: never names the company '{company}'")
    nums = re.findall(r"\b\d[\d,.]*\b", body)
    if not nums:
        problems.append("body: no number (proof should be quantified)")
    max_nums = 10 if soham else MAX_NUMBERS
    if len(nums) > max_nums:
        problems.append(f"body: {len(nums)} numbers, max {max_nums} (reads like a brag sheet)")
    if len(re.findall(r"https?://|\b\w+\.(?:com|dev|io|ai|app)\b", body)) > (8 if soham else 2):
        problems.append("body: too many links")

    # Human-voice checks.
    if soham:
        required = [
            ("love", "the 'I love everything about what <Company> is doing' opener"),
            ("heads down", "the heads-down personal line"),
            ("0 to 1", "the '0 to 1 or 1 to 100' line"),
            ("tejas.is-a.dev", "the portfolio link"),
            ("early team", "the early-team close"),
        ]
        for needle, label in required:
            if needle not in low_body.replace("heads-down", "heads down"):
                problems.append(f"soham: missing {label}")
    else:
        if not re.search(r"\bI'm\b|\bI am\b|\bI’m\b", body[:350]):
            problems.append("voice: first 350 chars should say who you are ('I'm Name, a ... student')")
        if "student" not in low_body:
            problems.append("voice: never says you are a student (Indian founders look for it)")
        if not re.search(r"\b\w+['’](?:m|ve|s|t|d|ll|re)\b", body):
            problems.append("voice: no contractions, reads stiff")
        if not re.search(ADMISSION, low_body):
            problems.append("voice: no honest admission of a gap (what you have not done)")
        sentences = [s for s in re.split(r"(?<=[.?!])\s+", re.sub(r"\s+", " ", body)) if len(s.split()) > 1]
        lengths = [len(s.split()) for s in sentences]
        if len(lengths) >= 4 and statistics.pstdev(lengths) < 3.5:
            problems.append("voice: sentences are all about the same length, reads machine-even")
        if "?" not in body:
            problems.append("voice: no question, the ask should be a small question")

    if dossier is not None:
        for f in dossier.get("facts", []):
            if not f.get("source", "").startswith("http"):
                problems.append(f"dossier: fact without source URL: {f.get('fact', '')[:60]}")
    return problems


def grams(text: str) -> set:
    w = re.findall(r"[a-z']+", text.lower())
    return {" ".join(w[i:i + 4]) for i in range(len(w) - 3)}


def body_of(text: str) -> str:
    return text.split("\n\n", 1)[1].replace("**", "") if "\n\n" in text else text


def sibling_problems(text: str, siblings: list[str]) -> list[str]:
    out = []
    mine = body_of(text)
    first = re.split(r"(?<=[.?!])\s", mine.split("\n\n", 1)[-1].strip())[0].lower()
    for path in siblings:
        with open(path, encoding="utf-8") as fh:
            other = body_of(fh.read())
        o_first = re.split(r"(?<=[.?!])\s", other.split("\n\n", 1)[-1].strip())[0].lower()
        if first and first == o_first:
            out.append(f"siblings: same opening sentence as {path}")
        a, b = grams(mine), grams(other)
        if a and b and len(a & b) / min(len(a), len(b)) > 0.25:
            out.append(f"siblings: too much shared wording with {path}")
    return out


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("draft")
    ap.add_argument("--company", required=True)
    ap.add_argument("--dossier")
    ap.add_argument("--siblings", nargs="*", default=[])
    ap.add_argument("--style", choices=["default", "soham"], default="default")
    a = ap.parse_args()
    with open(a.draft, encoding="utf-8") as fh:
        text = fh.read()
    dossier = None
    if a.dossier:
        with open(a.dossier, encoding="utf-8") as fh:
            dossier = json.load(fh)
    problems = lint(text, a.company, dossier, a.style) + sibling_problems(text, a.siblings)
    for p in problems:
        print("FAIL", p)
    if not problems:
        print("ok")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
