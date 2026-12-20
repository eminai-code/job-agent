# Search configuration (edit freely)

## Keywords
Primary: Werkstudent, Werkstudentin, Working Student, Student Assistant
Field keywords (from /build-profile, most relevant first — combine with "Werkstudent"):
- Data Analytics / Data Analyst / Datenanalyse
- Business Intelligence / Reporting / Power BI / Tableau
- Data Science / KI / AI / Machine Learning
- Data Engineering / Python
- IT-Controlling / Controlling
- Einkauf / Procurement
- Digitalisierung / Automatisierung

## Employment type — PART-TIME ONLY (user rule, 2026-12-17)
Keep only **Teilzeit / Part-time / Werkstudent** jobs (≤ 20 h/week in the semester).
Use the board's part-time filter where it has one (LinkedIn "Employment type: Part-time", Indeed "Teilzeit",
StepStone "Teilzeit"). Exclude:
- Vollzeit / Full-time (also when LinkedIn shows "Full-time" on a "Werkstudent / Praktikant" ad)
- Praktikum / Internship / Intern / Praktikant / Pflichtpraktikum (usually full-time) — unless the same ad
  explicitly offers a part-time Werkstudent variant
- Ausbildung, Minijob ohne Studium, Senior, Trainee, Festanstellung

## Locations — Munich, Rosenheim and surroundings ONLY (user rule, 2026-12-17)
- München — radius 50 km — **hybrid/remote jobs only** (add "Homeoffice"/"remote" filter where the board offers one)
- Rosenheim — radius 30 km — on-site, hybrid or remote
- The job's office/location must be inside these areas. **No jobs in other cities** (e.g. Düsseldorf, Berlin,
  Hamburg, Offenbach), and no "Germany"/"remote anywhere" jobs whose company has no Munich/Rosenheim-area office.
  Do not run "remote Germany" searches.

## Job boards (search URLs; `{q}` = keyword, `{loc}` = city)
| Source | URL | Access |
|---|---|---|
| StepStone | https://www.stepstone.de/jobs/{q}/in-{loc}?radius=30&age=age_1&sort=2 | WebFetch works (age filter unreliable → check "vor X Stunden") |
| Indeed | https://de.indeed.com/jobs?q={q}&l={loc}&radius=25&fromage=1&sort=date | WebFetch, else Chrome |
| LinkedIn | https://www.linkedin.com/jobs/search/?keywords={q}&location={loc}&distance=25&f_TPR=r86400&sortBy=DD | Chrome (logged in); public fallback: https://www.linkedin.com/jobs-guest/jobs/api/seeMoreJobPostings/search?keywords={q}&location={loc}&f_TPR=r86400 |
| Xing | https://www.xing.com/jobs/search?keywords={q}&location={loc}&radius=50&sort=date | Chrome (logged in) |
| Bundesagentur für Arbeit | https://www.arbeitsagentur.de/jobsuche/suche?was={q}&wo={loc}&umkreis=50&veroeffentlichtseit=1 | Chrome (JS page) |
| Glassdoor | https://www.glassdoor.de/Job/{loc}-{q}-jobs-SRCH_IL.0,7_IC.htm?fromAge=1 | Chrome |

## Company career pages (checked directly, newest first)
### München & Umgebung
Siemens, BMW Group, Allianz, Munich Re, Infineon (Neubiberg), Rohde & Schwarz, MAN Truck & Bus,
Linde, Airbus (Ottobrunn/Taufkirchen), MTU Aero Engines, Knorr-Bremse, ProSiebenSat.1 (Unterföhring),
Celonis, Personio, Sixt (Pullach), TÜV SÜD, Giesecke+Devrient, Wacker Chemie, Google München,
Microsoft München, IBM, Apple München, Roche (Penzberg), Deloitte/PwC/EY/KPMG München

### Rosenheim & Umgebung
Gabor Shoes, Kathrein (Rosenheim), Hamberger Industriewerke (Stephanskirchen), Schattdecor (Thansau),
Meggle (Wasserburg), Stadtwerke Rosenheim, Technische Hochschule Rosenheim, Rosenberger (Fridolfing)

Add/remove companies here — the agent reads this list every run.
