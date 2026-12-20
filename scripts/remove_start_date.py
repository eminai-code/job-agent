"""One-off (19.12.2026): remove the "mid-January 2027" start date from CVs and cover letters.

Touches profile/ base documents (backup in profile/original/backup_2026-12-19/), every
applications/*/ CV + cover letter (.docx and .md), and the letters_*.py content files.
form_answers.md keeps the start date (application forms ask for it).
PDFs must be re-exported afterwards (Word).
"""
import re
import shutil
import sys
from pathlib import Path

import docx

ROOT = Path(__file__).resolve().parent.parent
SUBS = [
    (r"Ab Mitte Januar 2027 stehe ich Ihnen mit", "Ich stehe Ihnen mit"),
    (r"I am available from mid-January 2027 for", "I am available for"),
    (r"I'm available from mid-January 2027 for", "I'm available for"),
    (r";\s*ab Mitte Januar 2027", ""),
    (r";\s*from mid-January 2027", ""),
]
LEFT = re.compile(r"Mitte Januar|mid-January|mid January", re.I)


def fix(text):
    for a, b in SUBS:
        text = re.sub(a, b, text)
    return text


def fix_docx(path):
    d = docx.Document(path)
    changed = False
    pars = list(d.paragraphs) + [p for t in d.tables for row in t.rows for c in row.cells for p in c.paragraphs]
    for p in pars:
        new = fix(p.text)
        if new == p.text:
            continue
        changed = True
        for r in p.runs:  # keep run formatting when the phrase sits inside one run
            r.text = fix(r.text)
        if p.text != new:  # phrase spans runs: collapse into the first run
            p.runs[0].text = new
            for r in p.runs[1:]:
                r._r.getparent().remove(r._r)
    if changed:
        d.save(path)
    left = [p.text for p in pars if LEFT.search(p.text)]
    return changed, left


def main():
    backup = ROOT / "profile" / "original" / "backup_2026-12-19"
    backup.mkdir(parents=True, exist_ok=True)
    for f in (ROOT / "profile").glob("*.*"):
        if f.suffix in (".docx", ".pdf") and not (backup / f.name).exists():
            shutil.copy2(f, backup / f.name)

    docs = list((ROOT / "profile").glob("*.docx")) + list((ROOT / "applications").glob("*/*.docx"))
    for f in docs:
        changed, left = fix_docx(f)
        if changed or left:
            print(("fixed " if changed else "      ") + str(f.relative_to(ROOT)), *(["  LEFT: " + x[:90] for x in left]), sep="\n")
    texts = list((ROOT / "applications").glob("*/cover_letter_*.md")) + list((ROOT / "scripts").glob("letters_*.py"))
    for f in texts:
        s = f.read_text(encoding="utf-8")
        n = fix(s)
        if n != s:
            f.write_text(n, encoding="utf-8")
            print("fixed", f.relative_to(ROOT))
        for line in n.splitlines():
            if LEFT.search(line):
                print("  LEFT in", f.name, ":", line.strip()[:90])


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
