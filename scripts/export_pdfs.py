"""Python twin of export_pdfs.ps1: DOCX -> PDF via Word COM, prints page counts.
Usage: python scripts/export_pdfs.py <dir> [<dir> ...]"""
import sys
from pathlib import Path

import win32com.client

word = win32com.client.DispatchEx("Word.Application")
word.Visible = False
try:
    for d in sys.argv[1:]:
        for f in sorted(Path(d).resolve().glob("*.docx")):
            doc = word.Documents.Open(str(f), False, True)
            pages = doc.ComputeStatistics(2)
            doc.SaveAs(str(f.with_suffix(".pdf")), 17)
            doc.Close(0)
            print(f"{f.parent.name}/{f.name}\t{pages} page(s)")
finally:
    word.Quit()
