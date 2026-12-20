---
name: find-jobs
description: Search job boards and company career pages for Werkstudent jobs in München/Rosenheim posted in the last 24 hours, analyze their requirements against the candidate profile, and write a daily report.
---

# Find Werkstudent jobs (last 24 h)

Prerequisite: `profile/candidate_profile.md` exists. If not, run `/build-profile` first.
Read `config/search.md` for keywords, locations, sources and companies.

## 1. Collect
For each location × keyword (primary keyword + the top 2–3 field keywords), query each source:
- **StepStone / Indeed**: WebFetch the search URL. Ask the fetch prompt to return title, company,
  location, posting age text, and the job URL for every listing. Read pages 1–2 only.
- **LinkedIn / Xing / Arbeitsagentur / Glassdoor**: use Claude in Chrome (load the chrome-browser
  skill first) in a new tab with the user's existing login. If not logged in or a CAPTCHA appears,
  skip that source and note it in the report — never type credentials. If Chrome isn't available,
  try the LinkedIn public guest URL with WebFetch.
- **Company career pages** in `config/search.md`: WebSearch `"<company> Werkstudent München karriere"`
  (or Rosenheim) to find the careers search URL once, then WebFetch it, sorted by newest if possible.
  Skip companies whose page won't render; list them under "not checked".

## 2. Filter
Keep a job only if ALL hold:
- **Part-time only**: Werkstudent / working student / Teilzeit. Drop full-time ("Vollzeit", LinkedIn
  "Full-time") and internships (Praktikum / Intern / Praktikant) unless the ad explicitly offers a
  part-time Werkstudent variant.
- **Location inside the Munich (50 km) or Rosenheim (30 km) area** — the job's office must be there.
  Drop other cities (Düsseldorf, Berlin, Hamburg, …) and "Germany / remote anywhere" ads without a
  Munich/Rosenheim-area office. Don't run Germany-wide searches.
- **Posted ≤ 24 h ago**, verified from the listing ("vor X Stunden", "heute", "Posted X hours ago",
  "1 day ago" counts only if the listing also shows a time/date within 24 h). Unverifiable → keep in
  a separate "age unverified" list, never in the main list.
Then deduplicate: `python scripts/tracker.py add '<json list>'` — only the returned `new` ids go on.
**Ids:** the id of a job is the hash of its URL. Take each id from the `add` result for that exact URL and
never re-number by list position; before writing the report run `python scripts/tracker.py verify <id>` for every
shortlisted job (must print OK) and check the report row's link is that job's URL.

## 3. Analyze each new job
WebFetch (or open in Chrome) the full posting and extract:
- Must-have requirements, nice-to-haves, language requirements (Deutsch C1? Englisch?),
  field of study, semester, hours/week, start date, duration, location/hybrid, contact person,
  application method (Easy Apply / Xing / StepStone / company ATS / email), required documents.

Compare against `profile/candidate_profile.md` and produce, per job:
- **Fit score 0–100** (must-haves weigh 70 %, nice-to-haves 20 %, logistics like hours/language 10 %).
- **Requirement match table**: requirement → ✅ met / ⚠️ partial / ❌ missing → evidence from profile.
- **Tailoring points**: 3–5 concrete things the resume and cover letter must highlight for this
  posting (which experience/project to move up, which keywords from the ad to mirror, which gap to
  address and how), always based on real profile content.
- **Dealbreakers** (e.g. requires German C2 and user has B1; requires enrollment in a specific field).

Update the tracker: `python scripts/tracker.py status <id> shortlisted` for fit ≥ 60, `skipped`
for dealbreakers. Save the score: `python scripts/tracker.py set <id> fit_score <n>` (and
`set <id> notes "<one-line reason>"`).

## 4. Report
Write `jobs/<YYYY-MM-DD>.md` (append a new section if it exists for the day):
1. Summary: counts per source, number new, number shortlisted, sources skipped and why.
2. **Ranked table**: # | id | Title | Company | Location | Posted | Source | Fit | Apply via | Link
3. Per shortlisted job: requirement match table + tailoring points + dealbreakers.
4. Lists: age-unverified jobs, low-fit jobs (one line each), companies not checked.
Then run `python scripts/tracker.py export --today` (today's jobs) and
`python scripts/tracker.py export` (all jobs) for the Excel files.

Finish by showing the user the ranked table and asking which job ids to prepare with `/apply-job`.
