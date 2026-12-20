"""Build application folders from a letters_<date>.py content file.

Usage: python scripts/make_applications.py scripts/letters_2026-12-17.py jobs/2026-12-17.md
Creates applications/<id>-<slug>/ with cover letter (.md + .docx), requirements.md,
resume_notes.md, form_answers.md. PDF export is done afterwards by export_pdfs.ps1 (Word).
"""
import copy
import importlib.util
import re
import sys
from datetime import date
from pathlib import Path

import docx
from docx.enum.text import WD_ALIGN_PARAGRAPH

ROOT = Path(__file__).resolve().parent.parent
BASE = {"de": ROOT / "profile" / "Anschreiben_Emin_Mammadov_DE.docx",
        "en": ROOT / "profile" / "Cover_Letter_Emin_Mammadov_EN.docx"}
CLOSING = {"de": "Mit freundlichen Grüßen", "en": "Kind regards,"}
CV = {"de": "profile/Lebenslauf_Emin_Mammadov_DE.pdf", "en": "profile/Resume_Emin_Mammadov_EN.pdf"}
CONTACT = (ROOT / "profile" / "contact.txt").read_text(encoding="utf-8").strip()


def set_text(par, text, bold=False):
    for r in par.runs[1:]:
        r._r.getparent().remove(r._r)
    par.runs[0].text = text
    par.runs[0].bold = bold


def build_docx(job, out):
    d = docx.Document(BASE[job["lang"]])
    ps = d.paragraphs
    sal = next(p for p in ps if p.text.startswith(("Sehr geehrt", "Dear")))
    close = next(p for p in ps if p.text.startswith(CLOSING[job["lang"]]))
    body = [p for p in ps if p._p.getparent() is sal._p.getparent()
            and ps.index(sal) < ps.index(p) < ps.index(close)]
    tmpl = body[0]
    for p in body[1:]:
        p._p.getparent().remove(p._p)
    # date (right) + subject (bold) before the salutation
    today = date.today()
    dtxt = f"Rosenheim, {today:%d.%m.%Y}" if job["lang"] == "de" else f"Rosenheim, {today:%d %B %Y}"
    for text, bold, align in [(dtxt, False, WD_ALIGN_PARAGRAPH.RIGHT), (job["subject"], True, None)]:
        el = copy.deepcopy(sal._p)
        sal._p.addprevious(el)
        p = docx.text.paragraph.Paragraph(el, sal._parent)
        set_text(p, text, bold)
        if align is not None:
            p.alignment = align
    set_text(sal, job["salutation"])
    set_text(tmpl, job["body"][0])
    anchor = tmpl
    for text in job["body"][1:]:
        el = copy.deepcopy(tmpl._p)
        anchor._p.addnext(el)
        anchor = docx.text.paragraph.Paragraph(el, tmpl._parent)
        set_text(anchor, text)
    d.save(out)


CV_DOCX = {"de": ROOT / "profile" / "Lebenslauf_Emin_Mammadov_DE.docx",
           "en": ROOT / "profile" / "Resume_Emin_Mammadov_EN.docx"}
PROFILE_HEAD = {"de": "PROFIL", "en": "SUMMARY"}
SKILLS_HEAD = {"de": "KENNTNISSE", "en": "SKILLS"}


def build_cv(job, out):
    """Tailored COPY of the CV: new profile paragraph + skills reordered. Original untouched."""
    d = docx.Document(CV_DOCX[job["lang"]])
    ps = d.paragraphs
    i = next(k for k, p in enumerate(ps) if p.text.strip() == PROFILE_HEAD[job["lang"]])
    set_text(ps[i + 1], job["cv_profile"])
    s = next(k for k, p in enumerate(ps) if p.text.strip() == SKILLS_HEAD[job["lang"]])
    skills = []
    for p in ps[s + 1:]:
        if p.style.name != "List Bullet":
            break
        skills.append(p)
    order = job.get("cv_skills_first", [])
    rank = lambda p: next((n for n, pre in enumerate(order) if p.text.startswith(pre)), len(order))
    originals = [copy.deepcopy(p._p) for p in sorted(skills, key=rank)]
    for p, el in zip(skills, originals):
        p._p.addprevious(el)
        p._p.getparent().remove(p._p)
    d.save(out)


def report_section(report, match):
    m = re.search(r"^### \d+\. " + re.escape(match) + r".*?(?=^### |^---|^## )", report, re.S | re.M)
    return m.group(0).strip() if m else "_(section not found in report)_"


def main(content_file, report_file):
    spec = importlib.util.spec_from_file_location("letters", content_file)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    report = Path(report_file).read_text(encoding="utf-8")
    cv_lines = {}  # folder -> resume_notes bullet per language (a folder may hold DE + EN)
    for job in mod.JOBS:
        folder = ROOT / "applications" / f"{job['id']}-{job['slug']}"
        folder.mkdir(parents=True, exist_ok=True)
        lang = job["lang"]
        stem = (f"Anschreiben_Mammadov_{job['company']}" if lang == "de"
                else f"Cover_Letter_Emin_Mammadov_{job['company']}")
        build_docx(job, folder / f"{stem}.docx")
        if job.get("cv_profile"):
            cv_stem = ("Lebenslauf_Emin_Mammadov_" if lang == "de" else "Resume_Emin_Mammadov_") + job["company"]
            build_cv(job, folder / f"{cv_stem}.docx")
        letter = "\n\n".join([f"**{job['subject']}**", job["salutation"], *job["body"],
                              CLOSING[lang], "Emin Mammadov"])
        (folder / f"cover_letter_{lang}.md").write_text(letter + "\n", encoding="utf-8")
        (folder / "requirements.md").write_text(
            f"# {job['subject']}\n\nJob id `{job['id']}` — from report {Path(report_file).name}\n\n"
            + report_section(report, job["match"]) + "\n", encoding="utf-8")
        cv_lines.setdefault(folder, [job["subject"], []])[1].append(
            f"- {lang.upper()}: attach tailored copy `{cv_stem}.pdf` in this folder (profile paragraph rewritten for this job, skills reordered; original CV unchanged). Content otherwise identical to `{CV[lang]}`."
            if job.get("cv_profile") else f"- {lang.upper()}: attach `{CV[lang]}` (no changes to the original file).")
        (folder / "form_answers.md").write_text(
            f"# Form answers — {job['id']}\n\n| Question | Answer |\n|---|---|\n"
            "| Start date | Mid-January 2027 (15.01.2027) |\n"
            "| Hours/week | 20 h semester, up to 40 h semester break |\n"
            "| Enrolled | Yes — Applied AI (B.Sc.), TH Rosenheim, 3rd semester |\n"
            "| Work permit | Valid German residence permit (Aufenthaltserlaubnis); no sponsorship needed |\n"
            "| Salary expectation | 17 € brutto per hour (default) |\n"
            "| Notice period | none |\n"
            f"| How did you find us | {job.get('source', 'LinkedIn / StepStone')} |\n"
            f"| Email / phone | {CONTACT} |\n",
            encoding="utf-8")
        print(folder.relative_to(ROOT), stem)
    for folder, (subject, lines) in cv_lines.items():
        (folder / "resume_notes.md").write_text(
            f"# CV notes — {subject}\n\n" + "\n".join(lines) + "\n"
            "- Send the version in the posting's language (CLAUDE.md rule 5); the other one is a spare.\n"
            "- Experience and education stay in reverse-chronological order; the cover letter carries the rest of the tailoring (see requirements.md → Tailoring).\n"
            "- If a form has a free-text 'summary' field, reuse the first two sentences of the letter.\n",
            encoding="utf-8")


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main(sys.argv[1], sys.argv[2])
