---
name: build-profile
description: Read the user's resume and cover letters in profile/ and write a structured candidate profile used for job matching.
---

# Build candidate profile

1. List files in `profile/`. Read every resume and cover letter (PDF via the pdf skill or Read tool,
   DOCX via the docx skill, TXT/MD directly). Expect German and English versions.
2. Write `profile/candidate_profile.md` with these sections, using only facts from the documents:
   - **Studies**: university, degree, field, semester, expected graduation, enrollment status
     (Werkstudent jobs require immatrikuliert status)
   - **Visa / work permit** Non-EU student, has a Residence Permit (e.g. non-EU student → 20h/week limit, 140 full days/year)
   - **Availability**: 20 Hours / week (40 hours/week during semester breaks), start date: in one month
   - **Languages** English : C1, German : B2, Russian : C1 with levels (CEFR if given)
   - **Hard skills / tools** Data analysis, Python, SQL, Excel, Tableau, Power BI, Git, Linux, Jupyter Notebook, Language models, NLP, ML, Deep Learning, Computer Vision, Data Visualization, Data Cleaning, Data Wrangling, Data Mining, Statistical Analysis, Predictive Modeling, Time Series Analysis, A/B Testing, Experiment Design
   - **Experience**: each role → company, dates, 2–4 concrete achievements
   - **Projects / certifications**
   - **Soft skills** that are backed by evidence in the documents
   - **Target roles**: 3–6 job title keywords that fit this profile (DE + EN)
   - **Strongest selling points** (top 5)
   - **Known gaps** (common Werkstudent requirements the profile lacks)
   - **Document inventory**: exact filename of each CV / cover letter and its language
3. Update the "Field keywords" list in `config/search.md` with the target roles.
4. Show the user the profile summary and ask them to correct anything wrong or missing
   (especially availability, hours, visa status, preferred fields).
