# /// script
# requires-python = ">=3.10"
# dependencies = ["openpyxl"]
# ///
"""Contacts sheet (contacts.xlsx) and the daily LinkedIn lookup quota.

  uv run contacts.py add --name N --designation D --company C \
      --linkedin URL --emails a@x.com,b@y.com [--email-source jd|site|github|guessed] [--status "draft r123"]
  uv run contacts.py list [--company C]
  uv run contacts.py quota [N] [--kind lookup|invite]
      lookup: non-connection profile views, 200 per day
      invite: connection requests sent by the agent, 150 per ISO week (the other 50 of the weekly 200 are the owner's)
      records N, prints usage, exits 1 when over the cap

Rows are merged on LinkedIn vanity, any shared email, or (name, company).
Emails accumulate as a comma-separated list. Files live next to the caller's cwd.
"""
import argparse
import datetime as dt
import json
import os
import re
import sys

from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font

SHEET = "contacts.xlsx"
QUOTA = "linkedin_quota.json"
CAPS = {"lookup": 200, "invite": 150}
HEADERS = ["Name", "Designation", "Company", "LinkedIn URL", "Emails",
           "Email Source", "Date Added", "Outreach Status"]
NAME, DESIG, COMPANY, LINKEDIN, EMAILS, SOURCE, ADDED, STATUS = range(8)


def vanity(url: str) -> str:
    m = re.search(r"linkedin\.com/in/([^/?#]+)", url or "", re.I)
    return m.group(1).lower() if m else ""


def split(csv: str) -> list[str]:
    return [e.strip() for e in (csv or "").split(",") if e.strip()]


def union(old: str, new: str) -> str:
    seen, out = set(), []
    for e in split(old) + split(new):
        if e.lower() not in seen:
            seen.add(e.lower())
            out.append(e)
    return ", ".join(out)


def load():
    if os.path.exists(SHEET):
        wb = load_workbook(SHEET)
        return wb, wb.active
    wb = Workbook()
    ws = wb.active
    ws.title = "Contacts"
    ws.append(HEADERS)
    for c in ws[1]:
        c.font = Font(bold=True)
    ws.freeze_panes = "A2"
    for col, w in zip("ABCDEFGH", (24, 28, 24, 42, 40, 14, 12, 30)):
        ws.column_dimensions[col].width = w
    return wb, ws


ROLE_INBOX = {"info", "hello", "hi", "contact", "contactus", "careers", "career", "jobs", "hr", "support", "team", "admin", "sales", "founders", "hey", "mail", "office"}

def personal(emails):
    return {e.lower() for e in emails if e.split("@")[0].lower() not in ROLE_INBOX}

def find_row(ws, name, company, linkedin, emails):
    v = vanity(linkedin)
    new_emails = personal(emails)
    for r in range(2, ws.max_row + 1):
        row = [ws.cell(r, c + 1).value or "" for c in range(8)]
        if v and vanity(row[LINKEDIN]) == v:
            return r
        if new_emails & personal(split(row[EMAILS])):
            return r
        if name and row[NAME].lower() == name.lower() and row[COMPANY].lower() == (company or "").lower():
            return r
    return None


def cmd_add(a):
    wb, ws = load()
    emails = split(a.emails)
    r = find_row(ws, a.name, a.company, a.linkedin, emails)
    if r is None:
        ws.append([a.name or "", a.designation or "", a.company or "", a.linkedin or "",
                   ", ".join(emails), a.email_source or "", dt.date.today().isoformat(), a.status or ""])
        print(f"added row {ws.max_row}")
    else:
        for col, val in ((NAME, a.name), (DESIG, a.designation), (COMPANY, a.company),
                         (LINKEDIN, a.linkedin), (STATUS, a.status)):
            if val:
                ws.cell(r, col + 1).value = val
        ws.cell(r, EMAILS + 1).value = union(ws.cell(r, EMAILS + 1).value, a.emails)
        if a.email_source:
            ws.cell(r, SOURCE + 1).value = union(ws.cell(r, SOURCE + 1).value, a.email_source)
        print(f"updated row {r}")
    wb.save(SHEET)


def cmd_list(a):
    _, ws = load()
    for r in range(2, ws.max_row + 1):
        row = [str(ws.cell(r, c + 1).value or "") for c in range(8)]
        if a.company and a.company.lower() not in row[COMPANY].lower():
            continue
        print(" | ".join(row))


def cmd_quota(a):
    d = dt.date.today()
    period = d.isoformat() if a.kind == "lookup" else "%d-W%02d" % d.isocalendar()[:2]
    data = json.load(open(QUOTA)) if os.path.exists(QUOTA) else {}
    bucket = data.setdefault(a.kind, {})
    bucket[period] = bucket.get(period, 0) + a.n
    json.dump(data, open(QUOTA, "w"))
    print(f"{bucket[period]}/{CAPS[a.kind]} {a.kind} ({period})")
    return 1 if bucket[period] > CAPS[a.kind] else 0


def main() -> int:
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    add = sub.add_parser("add")
    for f in ("name", "designation", "company", "linkedin", "emails", "email_source", "status"):
        add.add_argument("--" + f.replace("_", "-"), dest=f, default="")
    add.set_defaults(fn=cmd_add)
    ls = sub.add_parser("list")
    ls.add_argument("--company", default="")
    ls.set_defaults(fn=cmd_list)
    q = sub.add_parser("quota")
    q.add_argument("n", nargs="?", type=int, default=0)
    q.add_argument("--kind", choices=sorted(CAPS), default="lookup")
    q.set_defaults(fn=cmd_quota)
    a = ap.parse_args()
    return a.fn(a) or 0


if __name__ == "__main__":
    import fcntl, os
    with open("/tmp/auto-apply-log.lock", "w") as _lk:
        fcntl.flock(_lk, fcntl.LOCK_EX)
        sys.exit(main())
