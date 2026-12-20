"""Job tracker: dedupes jobs by URL and keeps their status in jobs/tracker.csv.

Usage:
  python scripts/tracker.py add '<json object or list>'   # prints which were new / duplicates
  python scripts/tracker.py list [--status new]           # print tracked jobs
  python scripts/tracker.py status <job-id> <status>      # new|shortlisted|prepared|needs_user|applied|rejected|interview|offer|skipped
  python scripts/tracker.py set <job-id> <field> <value>  # e.g. fit_score 78
  python scripts/tracker.py get <job-id>               # print one job as JSON
  python scripts/tracker.py verify <job-id>            # OK if id == hash(url) of the stored url, else MISMATCH
  python scripts/tracker.py export [--today]              # jobs/tracker.xlsx, or jobs/jobs_<date>.xlsx

Job fields: title, company, location, url, source, posted, fit_score, language, notes
"""
import csv
import hashlib
import json
import sys
from datetime import datetime
from pathlib import Path
from urllib.parse import urlsplit, urlunsplit

ROOT = Path(__file__).resolve().parent.parent
CSV_PATH = ROOT / "jobs" / "tracker.csv"
FIELDS = ["id", "found_at", "status", "title", "company", "location", "url", "source",
          "posted", "fit_score", "language", "notes"]
STATUSES = {"new", "shortlisted", "prepared", "needs_user", "applied", "rejected", "interview", "offer", "skipped"}


def norm_url(url: str) -> str:
    p = urlsplit(url.strip())
    # drop tracking query params / fragments; keep path (job ids usually live there)
    keep_query = p.query if "linkedin.com" not in p.netloc and "currentJobId" in p.query else ""
    if "indeed." in p.netloc:  # Indeed job id lives in ?jk=
        jk = [q for q in p.query.split("&") if q.startswith("jk=")]
        keep_query = jk[0] if jk else ""
    return urlunsplit((p.scheme.lower(), p.netloc.lower(), p.path.rstrip("/"), keep_query, ""))


def job_id(job: dict) -> str:
    key = norm_url(job.get("url", "")) or f"{job.get('company','')}|{job.get('title','')}".lower()
    return hashlib.sha1(key.encode()).hexdigest()[:8]


def load() -> list[dict]:
    if not CSV_PATH.exists():
        return []
    with CSV_PATH.open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def save(rows: list[dict]) -> None:
    CSV_PATH.parent.mkdir(parents=True, exist_ok=True)
    with CSV_PATH.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS, extrasaction="ignore")
        w.writeheader()
        w.writerows(rows)


def cmd_add(payload: str) -> None:
    data = json.loads(payload)
    jobs = data if isinstance(data, list) else [data]
    rows = load()
    by_id = {r["id"]: r for r in rows}
    # also dedupe the same job reposted on different boards (company + title)
    seen_ct = {(r["company"].lower().strip(), r["title"].lower().strip()) for r in rows}
    new, dup = [], []
    for j in jobs:
        jid = job_id(j)
        ct = (j.get("company", "").lower().strip(), j.get("title", "").lower().strip())
        if jid in by_id or ct in seen_ct:
            dup.append(jid)
            continue
        row = {k: str(j.get(k, "")) for k in FIELDS}
        row.update(id=jid, found_at=datetime.now().isoformat(timespec="minutes"),
                   status="new", url=j.get("url", ""))
        rows.append(row)
        by_id[jid] = row
        seen_ct.add(ct)
        new.append(jid)
    save(rows)
    print(json.dumps({"new": new, "duplicates": dup}))


def cmd_list(status: str | None) -> None:
    for r in load():
        if status and r["status"] != status:
            continue
        print(f"{r['id']}  [{r['status']:<11}] {r['found_at'][:10]} fit={r['fit_score']:<3} {r['title']} — "
              f"{r['company']} ({r['location']}) [{r['source']}]")


def cmd_status(jid: str, status: str) -> None:
    if status not in STATUSES:
        sys.exit(f"status must be one of {sorted(STATUSES)}")
    rows = load()
    for r in rows:
        if r["id"] == jid:
            r["status"] = status
            save(rows)
            print(f"{jid} -> {status}")
            return
    sys.exit(f"no job {jid}")


def cmd_set(jid: str, field: str, value: str) -> None:
    if field not in FIELDS or field in ("id", "found_at", "status"):
        sys.exit(f"field must be one of {FIELDS[3:]}")
    rows = load()
    for r in rows:
        if r["id"] == jid:
            r[field] = value
            save(rows)
            print(f"{jid}.{field} = {value}")
            return
    sys.exit(f"no job {jid}")


def cmd_get(jid: str) -> None:
    for r in load():
        if r["id"] == jid:
            print(json.dumps(r, ensure_ascii=False, indent=2))
            return
    sys.exit(f"no job {jid}")


def _write_xlsx(rows: list[dict], out: Path, title: str) -> Path:
    from openpyxl import Workbook
    from openpyxl.styles import Font, PatternFill
    cols = ["id", "fit_score", "status", "title", "company", "location", "posted", "source",
            "language", "notes", "url", "found_at"]
    widths = [10, 8, 12, 50, 30, 22, 14, 12, 9, 50, 40, 17]
    wb = Workbook()
    ws = wb.active
    ws.title = title[:31]
    ws.append([c.replace("_", " ").title() for c in cols])
    for c in ws[1]:
        c.font = Font(bold=True, color="FFFFFF")
        c.fill = PatternFill("solid", fgColor="305496")
    rows = sorted(rows, key=lambda r: -int(r["fit_score"] or 0))
    for r in rows:
        ws.append([int(r[k]) if k == "fit_score" and r[k].isdigit() else r[k] for k in cols])
        link = ws.cell(row=ws.max_row, column=cols.index("url") + 1)
        if r["url"]:
            link.hyperlink = r["url"]
            link.font = Font(color="0563C1", underline="single")
        score = r["fit_score"]
        if score.isdigit():
            color = "C6EFCE" if int(score) >= 75 else "FFEB9C" if int(score) >= 60 else "FFC7CE"
            ws.cell(row=ws.max_row, column=2).fill = PatternFill("solid", fgColor=color)
    for i, w in enumerate(widths, 1):
        ws.column_dimensions[ws.cell(row=1, column=i).column_letter].width = w
    ws.freeze_panes = "A2"
    ws.auto_filter.ref = ws.dimensions
    try:
        wb.save(out)
    except PermissionError:  # file is open in Excel
        out = out.with_name(out.stem + datetime.now().strftime("_%H%M") + out.suffix)
        wb.save(out)
    return out


def cmd_export(today_only: bool) -> None:
    rows = load()
    if today_only:
        day = datetime.now().strftime("%Y-%m-%d")
        rows = [r for r in rows if r["found_at"].startswith(day)]
        out = _write_xlsx(rows, CSV_PATH.parent / f"jobs_{day}.xlsx", f"Jobs {day}")
    else:
        out = _write_xlsx(rows, CSV_PATH.with_suffix(".xlsx"), "All jobs")
    print(out)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    a = sys.argv[1:]
    if not a:
        sys.exit(__doc__)
    if a[0] == "add":
        cmd_add(a[1] if len(a) > 1 else sys.stdin.read())
    elif a[0] == "list":
        cmd_list(a[2] if len(a) > 2 and a[1] == "--status" else None)
    elif a[0] == "status":
        cmd_status(a[1], a[2])
    elif a[0] == "set":
        cmd_set(a[1], a[2], a[3])
    elif a[0] == "get":
        cmd_get(a[1])
    elif a[0] == "verify":
        r = next((r for r in load() if r["id"] == a[1]), None)
        if r is None:
            sys.exit(f"{a[1]} not found")
        real = job_id(r)
        print(f"OK {a[1]}" if real == a[1] else f"MISMATCH {a[1]}: stored url hashes to {real}")
    elif a[0] == "export":
        cmd_export("--today" in a)
    else:
        sys.exit(__doc__)
