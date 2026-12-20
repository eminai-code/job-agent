# Daily Werkstudent job search — started by Windows Task Scheduler at 08:00.
# Stage 1: /find-jobs headless. Stage 2: /daily-apply - DE+EN resume/cover letter for today's shortlist,
# then submission via Claude in Chrome (needs Chrome open and logged in). Shows results, opens today's Excel.
$ErrorActionPreference = "Continue"
Set-Location $PSScriptRoot
[Console]::OutputEncoding = [System.Text.Encoding]::UTF8
$Host.UI.RawUI.WindowTitle = "Werkstudent Job Agent"
$day = Get-Date -Format "yyyy-MM-dd"
New-Item -ItemType Directory -Force jobs | Out-Null

Write-Host "=== Werkstudent job search $day $(Get-Date -Format HH:mm) ===" -ForegroundColor Cyan
Write-Host "Searching (takes 10-30 minutes)..." -ForegroundColor Cyan

$allowed = "Skill,Read,Write,Edit,Glob,Grep,WebSearch,WebFetch," +
           "Bash(python scripts/tracker.py:*),PowerShell(python scripts/tracker.py:*)"
$prompt = "Run /find-jobs now (unattended daily run, nobody can answer questions). " +
          "Use only WebFetch/WebSearch sources; list Chrome-only sources under 'not checked'. " +
          "End with the ranked table of today's new jobs."

& "$env:USERPROFILE\.local\bin\claude.exe" -p $prompt --allowedTools $allowed |
    Tee-Object -FilePath "jobs\run_$day.log"

# Stage 2: compile DE+EN documents for today's shortlist and submit (guardrails in .claude/skills/daily-apply)
Write-Host ""
Write-Host "=== Preparing and submitting applications for today's shortlist ===" -ForegroundColor Cyan
$applyAllowed = $allowed + ",Bash(python scripts/make_applications.py:*)," +
    "PowerShell(python scripts/make_applications.py:*)," +
    "Bash(powershell -NoProfile -ExecutionPolicy Bypass -File scripts/export_pdfs.ps1:*)," +
    "PowerShell(powershell -NoProfile -ExecutionPolicy Bypass -File scripts/export_pdfs.ps1:*)," +
    "PowerShell(& scripts/export_pdfs.ps1:*),mcp__claude-in-chrome__*"
$applyPrompt = "Run /daily-apply now (unattended daily run, nobody can answer questions). " +
    "Follow every guardrail in its SKILL.md; when one is not met set status needs_user and continue. " +
    "End with the applications table."
& "$env:USERPROFILE\.local\bin\claude.exe" -p $applyPrompt --chrome --allowedTools $applyAllowed |
    Tee-Object -FilePath "jobs\apply_$day.log"

# Always produce today's Excel, even if the agent skipped that step
python scripts\tracker.py export | Out-Null
$xlsx = python scripts\tracker.py export --today
Write-Host ""
Write-Host "=== Applied / needs you ===" -ForegroundColor Cyan
python scripts\tracker.py list --status applied | Select-String $day
python scripts\tracker.py list --status needs_user
Write-Host ""
Write-Host "Excel: $xlsx"
Write-Host "Report: $PSScriptRoot\jobs\$day.md"
if (Test-Path $xlsx) { Start-Process $xlsx }
Read-Host "Press Enter to close"
