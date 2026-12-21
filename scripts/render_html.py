#!/usr/bin/env python3
"""Turn a draft file into JSON for the Gmail draft tool: plain body plus HTML with bold.

Draft file: 'Subject: ...', blank line, body. **text** marks a bold span.
Usage: render_html.py draft.txt   -> {"subject", "body", "htmlBody", "mimeType"}
"""
import html
import json
import re
import sys

LINK = re.compile(r"(https?://[^\s<]+|\bgithub\.com/[^\s<]+|\b[\w-]+\.is-a\.dev\b)")


def render(text: str) -> dict:
    m = re.match(r"\s*Subject:\s*(.+?)\s*\n\s*\n(.*)", text, re.S)
    subject, body = m.group(1), m.group(2).strip()
    plain = body.replace("**", "")
    paras = []
    for p in re.split(r"\n\s*\n", body):
        h = html.escape(p.strip())
        h = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", h)
        h = LINK.sub(lambda x: '<a href="%s">%s</a>' % (x.group(0) if x.group(0).startswith("http") else "https://" + x.group(0), x.group(0)), h)
        paras.append("<p>%s</p>" % h.replace("\n", "<br>"))
    return {"subject": subject, "body": plain, "htmlBody": "\n".join(paras), "mimeType": "multipart/alternative"}


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as fh:
        print(json.dumps(render(fh.read())))
