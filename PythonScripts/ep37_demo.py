#!/usr/bin/env python3
"""
SecAI+ CY0-001 | Episode 37 Demo
AI for Vulnerability Analysis
───────────────────────────────
Simulates AI vulnerability analysis: static pattern detection,
behavioral anomaly scoring, and risk-adjusted CVE prioritization
incorporating CVSS, exploitability-in-the-wild, asset criticality,
and network exposure.
"""

import time

RESET  = "\033[0m";  BOLD   = "\033[1m"
TEAL   = "\033[36m"; BLUE   = "\033[34m"
GREEN  = "\033[32m"; YELLOW = "\033[33m"
RED    = "\033[31m"; GREY   = "\033[90m"

def banner(t):
    print(f"\n{BOLD}{TEAL}{'─'*66}\n  {t}\n{'─'*66}{RESET}")

def show(label, status, detail=""):
    icons = {"CRITICAL":f"{RED}[CRIT]{RESET}", "HIGH":f"{RED}[HIGH]{RESET}",
             "MEDIUM":f"{YELLOW}[MED]{RESET}", "LOW":f"{GREY}[LOW]{RESET}",
             "ANOMALY":f"{YELLOW}[ANOM]{RESET}", "NORMAL":f"{GREEN}[NORM]{RESET}",
             "PASS":f"{GREEN}[PASS]{RESET}", "FAIL":f"{RED}[FAIL]{RESET}"}
    icon = icons.get(status, f"{BLUE}[INFO]{RESET}")
    print(f"  {icon}  {label:<44}  {GREY}{detail}{RESET}")
    time.sleep(0.04)

def section(t):
    print(f"\n{BOLD}{BLUE}▶  {t}{RESET}")

banner("SecAI+  |  Episode 37  |  AI Vulnerability Analysis")

# ─── Static Pattern Detection ─────────────────────────────────────────────
section("Static Analysis — AI Pattern Recognition")

VULNERABILITY_PATTERNS = [
    {"id": "V001", "type": "Buffer overflow",    "file": "parser.c",    "line": 142,
     "pattern": "strcpy without bounds check",   "severity": "HIGH"},
    {"id": "V002", "type": "SQL injection sink",  "file": "db_utils.py", "line": 38,
     "pattern": "unsanitized input in query",     "severity": "HIGH"},
    {"id": "V003", "type": "Weak cryptography",   "file": "crypto.py",   "line": 71,
     "pattern": "MD5 used for password hashing",  "severity": "MEDIUM"},
    {"id": "V004", "type": "Hardcoded credential","file": "config.yaml",  "line": 12,
     "pattern": "literal secret in config file",  "severity": "CRITICAL"},
    {"id": "V005", "type": "Path traversal",      "file": "fileserv.py", "line": 88,
     "pattern": "user-controlled path component", "severity": "HIGH"},
    {"id": "V006", "type": "Logging statement",   "file": "main.py",     "line": 201,
     "pattern": "debug log only",                 "severity": "LOW"},
]

for v in VULNERABILITY_PATTERNS:
    show(f"{v['id']}: {v['type']} in {v['file']}:{v['line']}",
         v["severity"], v["pattern"])

critical = sum(1 for v in VULNERABILITY_PATTERNS if v["severity"] == "CRITICAL")
high     = sum(1 for v in VULNERABILITY_PATTERNS if v["severity"] == "HIGH")
print(f"\n  Static analysis: {RED}{critical} CRITICAL{RESET}  {RED}{high} HIGH{RESET}  "
      f"{sum(1 for v in VULNERABILITY_PATTERNS if v['severity'] == 'MEDIUM')} MEDIUM  "
      f"{sum(1 for v in VULNERABILITY_PATTERNS if v['severity'] == 'LOW')} LOW")

# ─── Behavioral Anomaly Detection ─────────────────────────────────────────
section("Dynamic Analysis — Behavioral Anomaly Detection")

BEHAVIORAL_EVENTS = [
    {"asset": "api-server-01", "event": "Unexpected outbound DNS query to *.onion",
     "baseline": "No external DNS", "anomaly_score": 0.91},
    {"asset": "db-server-02",  "event": "Child process spawned: /bin/bash from java",
     "baseline": "No shell spawns from JVM",   "anomaly_score": 0.88},
    {"asset": "web-app-01",    "event": "Normal HTTP request pattern",
     "baseline": "Consistent with baseline",    "anomaly_score": 0.11},
    {"asset": "auth-service",  "event": "Memory region access: /proc/1/mem from app process",
     "baseline": "No /proc filesystem access",  "anomaly_score": 0.95},
    {"asset": "worker-node-3", "event": "Scheduled batch job completed successfully",
     "baseline": "Expected pattern",            "anomaly_score": 0.07},
    {"asset": "api-server-01", "event": "Config file read by web worker process",
     "baseline": "Occasional — within tolerance","anomaly_score": 0.32},
]

ANOMALY_THRESHOLD = 0.70
for ev in BEHAVIORAL_EVENTS:
    is_anomaly = ev["anomaly_score"] >= ANOMALY_THRESHOLD
    show(f"{ev['asset']}: {ev['event'][:38]}",
         "ANOMALY" if is_anomaly else "NORMAL",
         f"score={ev['anomaly_score']}  baseline: {ev['baseline'][:35]}")

# ─── Risk-Adjusted CVE Prioritization ─────────────────────────────────────
section("AI Vulnerability Prioritization — Risk-Adjusted Ranking")

CVE_INVENTORY = [
    {"cve": "CVE-2026-1001", "cvss": 9.8, "exploited_wild": True,  "asset": "payment-api",
     "internet_facing": True,  "asset_criticality": 1.0},
    {"cve": "CVE-2025-8844", "cvss": 7.5, "exploited_wild": False, "asset": "dev-laptop-12",
     "internet_facing": False, "asset_criticality": 0.2},
    {"cve": "CVE-2026-2201", "cvss": 8.1, "exploited_wild": True,  "asset": "vpn-gateway",
     "internet_facing": True,  "asset_criticality": 0.9},
    {"cve": "CVE-2025-5512", "cvss": 6.5, "exploited_wild": False, "asset": "internal-wiki",
     "internet_facing": False, "asset_criticality": 0.3},
    {"cve": "CVE-2026-3390", "cvss": 9.1, "exploited_wild": False, "asset": "backup-server",
     "internet_facing": False, "asset_criticality": 0.7},
    {"cve": "CVE-2024-9977", "cvss": 5.3, "exploited_wild": False, "asset": "test-environment",
     "internet_facing": False, "asset_criticality": 0.1},
]

def ai_priority_score(cve: dict) -> float:
    score = cve["cvss"] / 10.0
    if cve["exploited_wild"]:  score *= 1.35
    score *= cve["asset_criticality"]
    if cve["internet_facing"]: score *= 1.20
    return min(round(score, 3), 1.0)

ranked = sorted(CVE_INVENTORY, key=ai_priority_score, reverse=True)

print(f"  {'Rank':<5} {'CVE':<16} {'CVSS':<6} {'Wild':<6} {'Facing':<8} "
      f"{'Criticality':<13} {'AI Score'}")
print(f"  {'─'*5} {'─'*16} {'─'*6} {'─'*6} {'─'*8} {'─'*13} {'─'*8}")
for i, cve in enumerate(ranked, 1):
    score = ai_priority_score(cve)
    col = RED if score > 0.75 else (YELLOW if score > 0.45 else GREY)
    wild_col  = RED if cve["exploited_wild"] else GREY
    face_col  = YELLOW if cve["internet_facing"] else GREY
    print(f"  {i:<5} {cve['cve']:<16} {cve['cvss']:<6.1f} "
          f"{wild_col}{'YES' if cve['exploited_wild'] else 'no':<6}{RESET} "
          f"{face_col}{'YES' if cve['internet_facing'] else 'no':<8}{RESET} "
          f"{cve['asset_criticality']:<13.1f} {col}{score:.3f}{RESET}")

print(f"""
  {BOLD}Prioritization insight:{RESET}
  CVE-2026-2201 (CVSS 8.1) ranks #{list(ranked).index(CVE_INVENTORY[2])+1} — above CVE-2026-3390 (CVSS 9.1, rank #{list(ranked).index(CVE_INVENTORY[4])+1})
  Reason: CVE-2026-2201 is exploited in the wild + internet-facing critical asset
  vs CVE-2026-3390 which is CVSS 9.1 but internal, non-facing, not actively exploited
  {GREY}This is risk-adjusted prioritization — CVSS alone would rank 9.1 above 8.1{RESET}""")

print(f"\n{BOLD}{TEAL}Exam Key Concepts — Episode 37{RESET}")
for c, n in [
    ("Static vs dynamic analysis", "Static=code review no execution; dynamic=behavioral monitoring during execution"),
    ("Anomaly detection advantage", "No signature required — effective against zero-days"),
    ("AI prioritization formula",  "CVSS + exploited_in_wild + asset_criticality + internet_facing"),
    ("Governance: data currency",  "Models must be continuously updated — stale data = missed threats"),
    ("Human validation",           "AI findings require analyst review before remediation pipeline entry"),
]:
    print(f"  {TEAL}•{RESET}  {BOLD}{c:<30}{RESET}  {GREY}{n}{RESET}")

print(f"""
{BOLD}{'─'*66}
Try It — Student Exercise
{'─'*66}{RESET}
1. Set CVE-2026-3390 exploited_wild=True and rerun — does it rise above CVE-2026-2201?
2. Add a new CVE with CVSS=5.0 but exploited_wild=True and internet_facing=True
   on a criticality=1.0 asset — where does it rank?
3. Raise ANOMALY_THRESHOLD to 0.90 — how many anomalies are suppressed?
4. Add a new behavioral event with anomaly_score=0.85 for "backup-server" and
   consider: what investigation step should follow?
{GREY}SecAI+ | CY0-001 | Episode 37{RESET}
""")
