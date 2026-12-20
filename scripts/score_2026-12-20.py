"""Apply fit scores / notes / status for the 2026-12-20 find-jobs run via tracker.py's functions."""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import tracker  # noqa: E402

sys.stdout.reconfigure(encoding="utf-8")

SCORES = [
    ("05b1df31", 72, "Outsourcing/vendor mgmt (MaRisk/DORA): contract compliance (paralegal) + supplier mgmt (procurement); mobile work; DE sehr gut needed (B2)", "shortlisted"),
    ("3ae36898", 70, "Python SW dev, Homeoffice möglich; Python/Git/Docker ok, Angular/Playwright/CI-CD missing; AI coding tools plus", "shortlisted"),
    ("7d006e9f", 70, "IT emergency mgmt, 20h, Home Office flexible; IT degree, Office, documentation ok; no language req stated", "shortlisted"),
    ("28cb4253", 68, "Jira PM support + dashboards, Homeoffice möglich; Jira not yet used (nice-to-have); structured coordination from procurement", "shortlisted"),
    ("27bd9613", 64, "Ops + process automation + Excel, Homeoffice möglich but partly on-site; DE sehr gut (B2)", "shortlisted"),
    ("94226a7e", 64, "Airborne comms PM: aviation background (ASG) + KPIs/pricing/tenders; field EE/aero (AI = comparable?), fluent DE needed (B2)", "shortlisted"),
    ("8dd7bb92", 63, "Frontend + Python data analytics, Mobilarbeit, start >=01.01.27, 12 months; HTML/CSS/JS advanced missing; 81 applicants", "shortlisted"),
    ("9ae3e884", 58, "Power BI/SQL/Excel fit but VBA/PowerShell/Power Platform partial, DE C1 required, hybrid not stated (Munich)", "new"),
    ("2316d478", 52, "Generic consulting, very good DE, 'renommierte Universität', hybrid not stated (Munich)", "new"),
    ("e3e70e03", 52, "ML/LLM/RAG production with PyTorch/HF - only coursework level; >200 applicants; hybrid not stated", "new"),
    ("fb92379c", 50, "LCA/PCF: field engineering/natural sciences, verhandlungssicheres DE; Python/AI tools only nice-to-have", "new"),
    ("d86f53aa", 45, "Admin inbox/invoices/SAP in contract mgmt; low skill match, hybrid not stated, LinkedIn says Vollzeit", "new"),
    ("3205de5e", 35, "Requires Wirtschafts-/Rechtswissenschaften or kaufm. Ausbildung; credit risk back office", "skipped"),
    ("dc4949d9", 30, "Requires BWL controlling/finance study + very good IFRS P&L/balance-sheet knowledge, fluent DE", "skipped"),
    ("3cfac2eb", 25, "Marketing study + German native/fluent required", "skipped"),
]

for jid, score, note, status in SCORES:
    tracker.cmd_set(jid, "fit_score", str(score))
    tracker.cmd_set(jid, "notes", note)
    tracker.cmd_status(jid, status)

print("--- verify ---")
rows = {r["id"]: r for r in tracker.load()}
for jid, *_ in SCORES:
    r = rows[jid]
    ok = tracker.job_id(r) == jid
    print(("OK " if ok else "MISMATCH ") + jid, r["company"], "|", r["url"])
