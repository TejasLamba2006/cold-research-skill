---
name: cold-research
description: Research a company and its key people, then draft a short, specific cold email to each of them (job or internship outreach). Use when asked to cold email a company, find who to contact, or rewrite a generic outreach draft. Drafts only, never sends.
---

# Cold research

A cold email is read in three lines. Those lines must prove you looked at the
company. One real fact about them, one real number about you, one small ask.

Evidence behind the rules (anecdotal, vendor-sourced; treat as direction):
emails under 100 words got about 2x the replies of 200+ words; founder or
manager inbox about 14% vs generic HR inbox about 2%; a company-specific line
about 13% vs a name-only merge about 5%; one follow-up adds roughly 50%, a
third touch starts to hurt.

## Inputs

- Company name and, if there is one, the posting URL.
- A candidate profile file (`candidate_profile.md` or similar) holding the
  sender's real facts. Proof numbers come only from here.

## Steps

1. **Dedup.** Skip if the company or recipient is already in the dedup list or
   in `contacts.xlsx`.
2. **Dossier.** Build `dossiers/<slug>.json` (schema below). Sources, in order:
   company site (home, about, product, careers, blog or changelog), the posting,
   the GitHub org, one search for recent launches or funding. Delegate this to a
   subagent with shell access; it needs no browser.
3. **People.** At most 2 per company: one decision-maker (founder, CTO, eng
   manager; at 100+ people the hiring manager for the team) and one engineer
   or recruiter. Cheapest source first: posting poster, site team page, GitHub
   commits, search `site:linkedin.com/in "<company>"`. Open LinkedIn profiles
   last, and count each non-connection profile view with `contacts.py quota`.
4. **Email address.** Prefer one stated in the posting, on the site, or in
   GitHub commits. A pattern guess (`first@`, `first.last@`) is allowed only
   when marked `guessed` in the sheet; never draft to a guess when a stated
   address exists.
5. **Record.** `uv run scripts/contacts.py add ...` for every person found,
   even those you do not email. The sheet is the long-term asset.
6. **Write.** One hook from the dossier + one proof from the profile + one ask.
   - Under 100 words, 3 to 4 short sentences, plain words.
   - Hook is a fact about their product, stage, or a problem they have, tied to
     something the sender actually did. No compliments ("love what you are
     building", "impressed by").
   - Proof is one achievement with a number, picked to match their stack.
   - Ask is small: a reply, ten minutes, or "point me to the right person". Not
     "any open position".
   - Subject: short (under 35 chars), lowercase, specific to them. Never
     "application", "opportunity", or the sender's name.
   - Link the portfolio or one repo. Attach a resume only if the posting asks
     for one.
7. **Humanize, then lint.** Run the text through a humanizer pass, then
   `uv run scripts/draft_lint.py draft.txt --company "<name>"`. Fix until it
   exits 0.
8. **Draft.** Create the mail as a Gmail draft. Never send. Log the draft ID,
   update the sheet's Outreach Status, add the company to the dedup list.
9. **Follow-up.** One, after 4 to 5 days, one line, new information if any.
   Stop after that.

## Dossier schema

```json
{
  "company": "Acme",
  "stage": "seed, 12 people",
  "facts": [
    {"fact": "Launched a Slack bot for invoices in Nov", "source": "https://acme.com/blog/..."}
  ],
  "stack": ["TypeScript", "Postgres"],
  "people": [
    {"name": "A. Person", "designation": "CTO", "linkedin": "https://linkedin.com/in/...", "emails": ["a@acme.com"], "email_source": "site"}
  ]
}
```

Every fact needs a source URL. `facts` may be empty. Empty is a valid result:
if no fact survives, write the hook from the posting text, and if that is empty
too, skip the company. Never fill a gap with a guess.

## Hard rules

- No invented facts, numbers, customers, or recipient names.
- No second framework, no stacked hooks: one hook per email.
- Do not email more than 2 people at one company.
- LinkedIn limits are real. Free accounts: a monthly cap on searches and
  non-connection profile views, a daily profile-view ceiling, about 3 notes per
  month on connection requests, and a roughly one-week invitation ban when
  tripped. Respect `contacts.py quota` and stop when LinkedIn shows a warning.
- Render and read 20 drafts before any bulk run.
