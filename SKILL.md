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
3. **People.** Every senior person you can verify at the company, not one:
   founders, C-level, VPs, heads, directors, engineering managers and leads,
   senior engineers on the relevant team, and the HR or recruiting lead. Each
   gets a separate email written for their role (founder: product and stage;
   tech lead: a technical detail; HR: role fit and logistics). Cheapest source
   first: posting poster, site team page, GitHub commits, search
   `site:linkedin.com/in "<company>"`. Open LinkedIn profiles last, and count
   each non-connection profile view with `contacts.py quota`. A research
   subagent can build the dossier and people list in parallel across companies.
4. **Email address.** Prefer one stated in the posting, on the site, or in
   GitHub commits. A pattern guess (`first@`, `first.last@`) is allowed only
   when marked `guessed` in the sheet; never draft to a guess when a stated
   address exists.
5. **Record.** `uv run scripts/contacts.py add ...` for every person found,
   even those you do not email. The sheet is the long-term asset.
6. **Write.** Sound like a student writing to a senior, not like a pitch.
   Shape: who I am, why this company (one fact), one proof, one honest gap, a
   small question. About 100 words.
   - **Open with who you are**, in first person: "I'm Tejas, a final-year CSE
     student in Delhi." Indian founders look for year and college, and it is
     what a person writes first.
   - **Hook** is one fact about their product or post, said the way you would
     say it to a friend ("sounds like a fun problem"), not a verdict ("the hard
     part is"). No compliments ("love what you are building", "impressed").
   - **Proof**: one or two things you actually did, one or two numbers at most.
     A list of wins reads like a brag sheet.
   - **One honest gap**, from the profile or the posting: what you have not
     done, or do not know. "I haven't built a logistics app before." This
     lowers their risk and is the strongest human signal. It must be true.
   - **Soham format (when the user asks for it, `draft_lint.py --style soham`):**
     the email is five short blocks in this order: opener "I love everything
     about what X is doing" plus one specific fact and a true no-hobbies,
     building, heads-down, 0 to 1 or 1 to 100 line; "wanted to see if there's
     room for an engineer on the early team"; one dense credentials sentence
     with links; one stack paragraph naming something shipped; "I'd love to be
     part of the early team at X" close. Subject "Engineering at X". Every
     claim stays true; the lint then drops the student/gap/question checks and
     keeps dashes, placeholders, link and word limits.
   - **One raw personal line** near the end (the Soham Parekh pattern: "I don't
     have many hobbies outside coding... building is the only thing I'm good
     at"). A plain, slightly vulnerable sentence about focus or what you
     actually spend time on. It reads as intensity, not politeness, and it is
     the line recruiters remember. It must be true: take it from the profile
     or the user, never invent hobbies or traits. Reword it per email; two
     mails to one company must not carry the same sentence.
   - **Ask** is a small question: "Is the role still open?", "Would a quick chat
     work?", "What would a small trial task look like?" Not "any open position",
     never a referral or mentoring request.
   - **Bold 2 or 3 short spans** (5 words max each) for what a reader with ten
     seconds must catch: who you are ("final-year CSE student"), the proof
     ("147 merged PRs"), sometimes the ask. Write them as `**text**` in the draft.
     More than 3 looks like a mass mailer.
   - **Do not reuse one skeleton.** Across a batch, vary the opener (start with
     the company hook in one, the role in another), the order, and the length.
     Three emails built the same way read like one template.
   - Plainer is more human: fragments are fine ("Haven't built that before."),
     skip polished transitions, and avoid stock admiration ("caught my eye",
     "fun problem"). Use contractions. Sign off with the first name only, or
     "Thanks," then first name. No "Respected Sir/Madam", no "kindly".
   - **Avoid the AI register** (Paul Graham: a "hard-hitting journalistic
     style" that "feels like being lied to"): punchy verdicts, "X, instead of
     Y", "which earned me", three parallel clauses, every sentence the same
     length, a tidy closing line.
   - Subject: under 35 chars, lowercase, specific to them. Never "application",
     "opportunity", or the sender's name.
   - Link the portfolio or one repo. Always attach the resume PDF to every
     cold email (`attachments` in the draft JSON).
7. **Lint, then read it aloud.** `uv run scripts/draft_lint.py draft.txt
   --company "<name>"` must exit 0. It checks length, banned and machine-sounding
   phrases, a who-I-am opener, contractions, an admitted gap, a question, and
   sentence-length variety. Then read the draft once as the recipient. If any
   sentence sounds like a LinkedIn post, rewrite it plainer.
8. **Send or draft.** `python3 scripts/render_html.py draft.txt > d.json` turns the
   `**bold**` spans into an HTML part (plain part keeps no asterisks). Default: create
   the Gmail draft: `draft_email -j @d.json --to <addr> --attachments cv.pdf`, log
   its ID, update the sheet's Outreach Status. If the user has authorised direct
   sending (the auto-apply project does, via its own send script), send through
   that script instead; never send a mail twice to one address.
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
- Emails to different people at one company must differ in opener, structure,
  and proof. Check with `draft_lint.py draft.txt --company X --siblings other.txt`.
- LinkedIn limits are real. Caps used here: 200 profile lookups per day and 150
  connection requests per ISO week for the agent (the owner sends the other 50
  of a 200 weekly allowance himself). Count with `contacts.py quota N --kind
  lookup|invite`. Spread invites across the week, since LinkedIn also restricts
  bursts, and stop at the first LinkedIn warning.
- Render and read 20 drafts before any bulk run.
- Close every browser tab you open as soon as you are done with it, and list open tabs before you report, so RAM and CPU stay free. Never close tabs you did not open.
