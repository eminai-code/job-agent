#!/bin/sh
# one-off tracker updates for the 2026-12-18 run
cd "$(dirname "$0")/.." || exit 1
s() {
  python scripts/tracker.py set "$1" fit_score "$2" >/dev/null
  python scripts/tracker.py set "$1" notes "$3" >/dev/null
  python scripts/tracker.py status "$1" "$4"
}
s f3afc64e 82 "Python/SQL/ML/GenAI data role; Garching campus, hybrid not stated - ask" shortlisted
s 3e563fa3 76 "Dataset curation/annotation; Homeoffice mix; DE B2 explicitly OK; all fields" shortlisted
s c0c87b88 68 "Process mgmt & audit tracking; mobile work; only good English required" shortlisted
s 3e681a04 66 "Procurement experience strong; BWL/SCM field + sehr gute Deutsch; hybrid not stated" shortlisted
s 42b68c72 63 "Risk mgmt & audit, Homeoffice; needs prior risk-mgmt practice; Power BI/Python plus" shortlisted
s beeeff5c 30 "Presence in Berlin office required - out of area" skipped
s 20c560ef 35 "Requires Master/PhD enrollment + German C1" skipped
s 8b3eef8e 40 "Requires Master enrollment + LLM code-analysis experience" skipped
s d45799d6 15 "Master's, C++/Rust compilers, on-site" skipped
s 3e5e92d9 42 "Marketing/content field; 40% Homeoffice" new
s e85640e8 30 "Title-only triage: investment management (finance)" new
s 792d9da1 30 "Title-only triage: product/process engineering" new
s 33af0e8a 30 "Title-only triage: life underwriting" new
s eb623344 35 "Title-only triage: customer support" new
s 2f73a117 30 "Title-only triage: insurance broker support" new
s f59f82ab 10 "Title-only triage: construction PM" new
s ec2f2f26 25 "Title-only triage: rental sales counter, Rosenheim" new
python scripts/tracker.py set a3689325 notes "Not analyzed - LinkedIn 429"
python scripts/tracker.py set 85ef9742 notes "Not analyzed - LinkedIn 429"
