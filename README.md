# cold-research

An agent skill for job and internship cold outreach. It researches the company and its people first, then drafts a short email that names one real fact about them and one real number about you. It only drafts. It never sends.

Works with any agent that loads `SKILL.md` skills (Claude Code, OMP, and similar).

## What is in here

| Path | Purpose |
|---|---|
| `SKILL.md` | The workflow: dossier, people, email address, write, lint, draft, follow-up |
| `scripts/draft_lint.py` | Fails drafts over 100 words, with a long subject, banned phrases, dashes, placeholders, no company name, no number |
| `scripts/contacts.py` | Keeps `contacts.xlsx` (name, designation, company, LinkedIn URL, emails) and a daily LinkedIn lookup quota |

## Install

```bash
git clone https://github.com/TejasLamba2006/cold-research-skill ~/.claude/skills/cold-research
```

Scripts use [uv](https://docs.astral.sh/uv/); dependencies install on first run.

```bash
uv run scripts/contacts.py add --name "A. Person" --designation CTO --company Acme \
  --linkedin https://linkedin.com/in/aperson --emails a@acme.com --email-source site
uv run scripts/draft_lint.py draft.txt --company Acme
```

## Basis

The rules come from public write-ups of student and new-grad cold email results and from open sales-research skills. The numbers are anecdotal and mostly vendor-sourced, so treat them as direction, not proof.

## Notes

`contacts.xlsx`, `linkedin_quota.json` and `dossiers/` hold personal data and are git-ignored.
LinkedIn limits apply to free accounts; the skill keeps lookups low by using other sources first.
