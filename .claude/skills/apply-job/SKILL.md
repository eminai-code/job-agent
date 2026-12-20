---
name: apply-job
description: Prepare a tailored cover letter and requirement checklist for a tracked job id, then submit the application through LinkedIn, Xing, StepStone or the company portal after the user confirms.
---

# Apply to a job

Argument: one or more job ids from `jobs/tracker.csv`.

## 1. Prepare (no confirmation needed)
1. `python scripts/tracker.py get <id>`, re-open the posting and confirm it is still online.
2. Create `applications/<id>-<company-slug>/` containing:
   - `requirements.md` — requirement match table (✅/⚠️/❌ + evidence) and the tailoring points.
   - `cover_letter_<de|en>.md` — tailored from the user's own cover letter in the posting's
     language. Structure: addressed to the contact person if known ("Sehr geehrte Frau …"),
     reference to the exact job title, 2–3 paragraphs that map the user's real experience to the
     top must-haves using the ad's keywords, availability (hours/week, start date), closing.
     Max one page. Never invent skills or experience (CLAUDE.md rule 4).
   - `resume_notes.md` — what to reorder/re-word in the CV for this job (the agent does not alter
     the original CV file unless the user asks; if asked, write a copy, not an overwrite).
   - `form_answers.md` — likely application-form answers (salary expectation, start date,
     hours/week, notice, work permit, how you found us), with blanks where only the user knows.
3. Export the cover letter to PDF (pdf or docx skill) named
   `Anschreiben_<Nachname>_<Company>.pdf` / `Cover_Letter_<Name>_<Company>.pdf`.
4. `python scripts/tracker.py status <id> prepared` and show the user the letter + checklist.

## 2. Submit (ONLY after explicit "yes, submit <id>")
Load the chrome-browser skill and open the posting in a new tab in the user's logged-in Chrome.
- **LinkedIn Easy Apply / Xing / StepStone Schnellbewerbung**: fill fields from the profile and
  `form_answers.md`, upload the correct-language CV and the tailored cover letter PDF.
- **Company ATS** (Workday, SuccessFactors, Personio, Softgarden, SmartRecruiters…): if an account
  is required, stop and let the user create/log in. Then fill the form the same way.
- **Email application**: draft the email with attachments and show it; the user sends it.
Before clicking the final submit button, show a screenshot/summary of everything entered and the
files attached, and wait for the user's "submit". On any CAPTCHA, unknown question (e.g. salary,
legal declarations) or login prompt: stop and ask.

After submission: save the confirmation (screenshot or text) to the application folder,
`python scripts/tracker.py status <id> applied`, and add the date to the daily report.
