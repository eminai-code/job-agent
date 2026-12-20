# job-agent

**An AI job-search assistant that finds Working Student (Werkstudent) positions for me every day and prepares tailored applications, built with Claude Code.**

## Why I built it

Searching for Working Student jobs took me hours every week: opening the same job portals again and again, reading every posting, checking whether I meet the requirements, and rewriting my cover letter and resume for each company. This agent does that work for me automatically, so I can spend my time on the applications that really fit instead of on searching.

## What it does

Every morning the agent runs on its own for about **10–30 minutes** and:

1. **Searches the job portals I selected**: LinkedIn, StepStone, Indeed and XING, plus the Bundesagentur für Arbeit, Glassdoor and the career pages of companies I follow.
2. **Keeps only relevant jobs**: Working Student / part-time positions in Munich, Rosenheim and the surrounding area, posted in the **last 24 hours**, with duplicates removed.
3. **Analyzes every vacancy**: company, location, working model, requirements, and which requirements I meet or don't meet, and gives each job a fit score.
4. **Reports the results** in three formats:
   - a ranked table directly in the **PowerShell terminal**,
   - an **Excel file** with all vacancies, companies and requirements (`jobs/jobs_YYYY-MM-DD.xlsx` plus an overall `jobs/tracker.xlsx`),
   - a daily Markdown report (`jobs/YYYY-MM-DD.md`).
5. **Compiles tailored application documents**: for every shortlisted job it creates a **cover letter and resume** matched to the job's requirements, in **German and English**, and sends the version in the posting's language.
6. **Helps with the application process**: it prepares a requirements checklist and form answers for each job and can submit applications through my own signed-in browser, within strict rules (see below).

## How it works

| Part | What it does |
|---|---|
| `run_daily.ps1` | Started by Windows Task Scheduler every day at 08:00. Runs the search, then the application step, then opens today's Excel file. |
| `run_job_agent.cmd` | Double-click to start the same run by hand. |
| `.claude/skills/find-jobs` | Searches the portals, filters the jobs, scores the fit and writes the report. |
| `.claude/skills/daily-apply` | Builds the DE + EN resume and cover letter for each shortlisted job and submits them when every rule is met. |
| `.claude/skills/apply-job` | Prepares one application by hand, e.g. `/apply-job <job-id>`. |
| `.claude/skills/build-profile` | Reads my documents and builds `profile/candidate_profile.md`, which every job is matched against. |
| `config/search.md` | Keywords, locations, radius, job portals and company list. Edit this to change the search. |
| `scripts/tracker.py` | Stores every job found (deduplicated by URL) with its status, and exports the Excel files. |
| `scripts/make_applications.py` | Generates the tailored cover letters and resumes as DOCX files. |
| `scripts/export_pdfs.ps1` | Converts the documents to PDF. |

## Rules the agent follows

- **Never invents qualifications.** Cover letters only re-word and re-emphasize real experience from my profile; gaps are flagged honestly in the checklist.
- **Never types passwords.** It only uses my own signed-in browser session; on a login page or CAPTCHA it stops and hands over to me.
- **Respects the job portals:** at most about 10 applications per platform per day, and no mass-scraping.
- **Only submits when everything checks out:** the posting is still online, every form question can be answered truthfully, and no account or login is needed. Otherwise the job is marked `needs_user` for me to review.

## Setup

1. Install [Claude Code](https://docs.claude.com/en/docs/claude-code/overview), Python 3 and Google Chrome with the Claude in Chrome extension.
2. Put your own resume and cover letter (DE and/or EN, DOCX + PDF) into `profile/`, and your email and phone number into `profile/contact.txt`.
3. In this folder, run `claude` and then `/build-profile` to create your candidate profile.
4. Adjust keywords, locations and companies in `config/search.md`.
5. Create a long-lived token with `claude setup-token` and save it as the user environment variable `CLAUDE_CODE_OAUTH_TOKEN`.
6. Create a Windows Task Scheduler task that runs `run_job_agent.cmd` every morning, or double-click it to run once.

## Privacy

Personal files are excluded by `.gitignore` and never uploaded: the documents in `profile/`, all `applications/`, the `jobs/` reports and tracker, and the scripts that contain personal cover-letter text.

## Built with

Claude Code · Python (python-docx, openpyxl) · PowerShell · Claude in Chrome
