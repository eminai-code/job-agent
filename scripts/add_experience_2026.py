"""One-off (19.12.2026): add the Lidl and Ramba Zamba working-student jobs to every CV, and a sentence
on how they improved the user's German to every cover letter (DE + EN).

Touches profile/ base documents (backup in profile/original/backup_2026-12-19b/), every
applications/*/ CV + letter (.docx, cover_letter_*.md) and the AVAIL texts in scripts/letters_*.py.
Idempotent: documents that already mention "Lidl" are skipped. Re-export PDFs afterwards.
"""
import copy
import re
import shutil
import sys
from pathlib import Path

import docx

ROOT = Path(__file__).resolve().parent.parent

S = {
    "de": ("Meine Deutschkenntnisse habe ich als Werkstudent im Verkauf bei Lidl in Miesbach im täglichen "
           "Kundenkontakt verbessert und baue sie derzeit als Werkstudent an Empfang und Kasse des Ramba Zamba "
           "Funparks in Rosenheim weiter aus."),
    "en": ("My job as a sales working student at Lidl in Miesbach, with daily customer contact, helped me improve "
           "my German, and my current working student job at the reception and ticket desk of Ramba Zamba "
           "Funpark in Rosenheim keeps helping me improve it."),
}
JOBS = {
    "de": [("Werkstudent – Empfang & Kasse", "06/2026 – heute", "Ramba Zamba Funpark, Rosenheim",
            ["Empfang und Kassenbetrieb: Ticketverkauf, Zahlungsabwicklung und Auskünfte für Gäste",
             "Tägliche Kommunikation auf Deutsch mit Gästen und Team – laufende Verbesserung meiner Deutschkenntnisse"]),
           ("Werkstudent – Verkauf", "01/2026 – 05/2026", "Lidl, Miesbach",
            ["Kassenbetrieb und Kundenservice in der Filiale",
             "Verbesserung meiner Deutschkenntnisse durch täglichen Kundenkontakt"])],
    "en": [("Working Student – Reception & Cashier", "06/2026 – present", "Ramba Zamba Funpark, Rosenheim",
            ["Reception and checkout: ticket sales, payment handling and answering guest questions",
             "Daily communication in German with guests and colleagues, continuously improving my German"]),
           ("Working Student – Sales", "01/2026 – 05/2026", "Lidl, Miesbach",
            ["Checkout operations and customer service in the store",
             "Improved my German through daily customer contact"])],
}
LANG_MARK = {"de": ("Deutsch (B2)",), "en": ("German (B2)", "German at B2")}


def doc_text(d):
    return "\n".join(p.text for p in d.paragraphs)


def add_jobs(path, lang):
    d = docx.Document(path)
    if "Lidl" in doc_text(d):
        return False
    ps = d.paragraphs
    h = next(k for k, p in enumerate(ps) if p.text.strip() in ("BERUFSERFAHRUNG", "WORK EXPERIENCE"))
    title_t, comp_t, bullet_t = ps[h + 1], ps[h + 2], ps[h + 3]
    anchor = title_t  # insert everything before the current first entry
    for title, dates, company, bullets in JOBS[lang]:
        for tmpl, texts in [(title_t, [title, "\t" + dates]), (comp_t, [company])] + [(bullet_t, [b]) for b in bullets]:
            el = copy.deepcopy(tmpl._p)
            anchor._p.addprevious(el)
            runs = docx.text.paragraph.Paragraph(el, anchor._parent).runs
            for r, t in zip(runs, texts):
                r.text = t
            for r in runs[len(texts):]:
                r._r.getparent().remove(r._r)
    d.save(path)
    return True


def add_sentence(path, lang):
    d = docx.Document(path)
    if "Lidl" in doc_text(d):
        return False
    p = next((p for p in d.paragraphs if any(m in p.text for m in LANG_MARK[lang])), None)
    if p is None:
        print("  NO LANGUAGE SENTENCE:", path.relative_to(ROOT))
        return False
    p.runs[-1].text = p.runs[-1].text.rstrip() + " " + S[lang]
    try:
        d.save(path)
    except PermissionError:
        print("  LOCKED (open in Word?), skipped:", path.relative_to(ROOT))
        return False
    return True


def main():
    backup = ROOT / "profile" / "original" / "backup_2026-12-19b"
    backup.mkdir(parents=True, exist_ok=True)
    for f in (ROOT / "profile").glob("*.*"):
        if f.suffix in (".docx", ".pdf") and not (backup / f.name).exists():
            shutil.copy2(f, backup / f.name)

    n_cv = n_letter = 0
    for f in list((ROOT / "profile").glob("*.docx")) + list((ROOT / "applications").glob("*/*.docx")):
        if f.name.startswith("~$"):  # Word lock file
            continue
        lang = "de" if f.name.startswith(("Lebenslauf", "Anschreiben")) else "en"
        if f.name.startswith(("Lebenslauf", "Resume")):
            n_cv += add_jobs(f, lang)
        else:
            n_letter += add_sentence(f, lang)
    print(f"CVs updated: {n_cv}, letters updated: {n_letter}")

    for f in (ROOT / "applications").glob("*/cover_letter_*.md"):
        lang = f.stem[-2:]
        s = f.read_text(encoding="utf-8")
        if "Lidl" in s:
            continue
        lines = s.split("\n")
        k = next((i for i, l in enumerate(lines) if any(m in l for m in LANG_MARK[lang])), None)
        if k is None:
            print("  NO LANGUAGE SENTENCE:", f.relative_to(ROOT))
            continue
        lines[k] = lines[k].rstrip() + " " + S[lang]
        f.write_text("\n".join(lines), encoding="utf-8")

    for f in (ROOT / "scripts").glob("letters_*.py"):
        s = f.read_text(encoding="utf-8")
        if "Lidl" in s:
            continue
        n = re.sub(r'(fachlich schnell ein\.)"\)', r'\1 ' + S["de"] + '")', s)
        n = re.sub(r'(German \(B2\) and French \(A2\)\.)"\)', r'\1 ' + S["en"] + '")', n)
        n = re.sub(r'(sowie Deutsch \(B2\)\.)(?=")', r'\1 ' + S["de"], n)
        if n != s:
            f.write_text(n, encoding="utf-8")
            print("updated", f.name)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
