---
name: daily-apply
description: Unattended morning run after /find-jobs - compile a tailored resume and cover letter in German AND English for every job shortlisted today, then submit each application (posting language) through the user's logged-in Chrome, within the guardrails below.
---

# Daily apply (unattended, standing authorization)

The user gave a **standing authorization** on 2026-12-19: every morning, applications to the jobs
shortlisted by that morning's /find-jobs run are submitted without asking per job. Nobody is at the
keyboard, so the guardrails below replace the per-job confirmation. When a guardrail is not met, do NOT
submit: set status `needs_user` with a one-line reason and move on.

## 1. Select
`python scripts/tracker.py list --status shortlisted` → keep only jobs whose `found_at` is today
(older shortlisted jobs are left for the user). Read each job's section in `jobs/<today>.md`.

## 2. Verify identity (mandatory — the 19.12. run mixed up ids)
For every job: `python scripts/tracker.py verify <id>` must print `OK`, the URL in `tracker.py get <id>`
must match the posting, and the report section you use must link to that same URL. Mismatch →
fix the tracker/report from the URL (id = hash of URL) before writing anything.

## 3. Compile documents (both languages, always)
1. Write `scripts/letters_<YYYY-MM-DD>.py` in the format of `scripts/letters_2026-12-19.py`: one
   `pair(...)` per job with a DE and an EN entry, each with `subject`, `salutation`, `body`,
   `cv_profile`, `cv_skills_first` (DE prefixes: Programmiersprachen, Datenbanken, Datenanalyse, BI,
   Tools, Microsoft Office; EN: Programming, Databases, "Data &", BI, Tools, Microsoft Office).
   Use `AVAIL_DE` / `AVAIL_EN` from that file — **no start date in letters or CVs** (user rule 2026-12-19).
2. Content rules: CLAUDE.md rule 4 (never invent; coursework only as "durch mein Studium"/"through my
   studies"; name real gaps briefly), rule 5 (German letters use "Sie"). Contact person if the ad names
   one, with a gender-neutral greeting ("Guten Tag <Vorname Nachname>," / "Dear <First Last>,"); never
   guess Herr/Frau. Max one page.
3. `python scripts/make_applications.py scripts/letters_<date>.py jobs/<date>.md`
4. `powershell -NoProfile -ExecutionPolicy Bypass -File scripts/export_pdfs.ps1 -Dirs <each new folder>`
5. Check: every letter PDF 1 page, every CV PDF 2 pages, company name in the letter = company on the
   posting. Then `python scripts/tracker.py status <id> prepared`.

## 4. Submit — only if ALL guardrails hold
Load the chrome-browser skill; open the posting in a **new tab** in the user's Chrome.

Guardrails (any "no" → `needs_user` + reason, no submission):
- Posting is still online, and title + company on the page match the prepared letter.
- Still part-time/Werkstudent, inside the Munich/Rosenheim area, fit ≥ 60, no dealbreaker in the
  report, not `age_unverified`, not a repost whose original ad may be closed (e.g. Jobster/Jobbird).
- The application path needs **no login, no new account and no password** (an already logged-in
  session is fine), and no CAPTCHA appears. Never type a password.
- Every form question can be answered truthfully from `form_answers.md` / `profile/candidate_profile.md`
  (salary 17 €/h, hours, enrollment, work permit, start "Mitte Januar 2027" only where a form field
  asks for a start date). Free-text essays, legal declarations, assessments/tests, or questions whose
  honest answer is unknown → stop.
- Email-only applications → do not send; leave a ready draft in the folder (`email_draft.md`).
- At most 10 submissions per platform today (CLAUDE.md rule 6); count today's `applied` first.

Submitting: upload the CV + cover letter PDFs **in the posting's language** (DE posting → Lebenslauf +
Anschreiben; EN posting → Resume + Cover Letter) from the job's folder; fill the form; before the final
click, save a summary of every field + attached file names to `applications/<folder>/submission.md`.
Click submit once. Save the confirmation text/screenshot note to `submission.md`, then
`python scripts/tracker.py status <id> applied`.

## 5. Report
Append to `jobs/<today>.md` a section **"Applications — <date> 08:xx"**: table id | company | title |
language sent | result (applied / needs_user + reason). Print that table as the final output.
