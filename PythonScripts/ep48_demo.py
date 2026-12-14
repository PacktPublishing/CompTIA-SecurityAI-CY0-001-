#!/usr/bin/env python3
"""
SecAI+ CY0-001 | Episode 48 Demo
CI/CD Integration with AI Security Testing
───────────────────────────────────────────
Simulates a full CI/CD security pipeline: pre-commit hooks,
SCA dependency scanning, SAST static analysis, DAST dynamic
testing, security gate enforcement, regression comparison,
and rollback decision logic.
"""

import time

RESET  = "\033[0m";  BOLD   = "\033[1m"
TEAL   = "\033[36m"; BLUE   = "\033[34m"
GREEN  = "\033[32m"; YELLOW = "\033[33m"
RED    = "\033[31m"; GREY   = "\033[90m"

def banner(t):
    print(f"\n{BOLD}{TEAL}{'─'*66}\n  {t}\n{'─'*66}{RESET}")

def finding(label, severity, detail=""):
    c = {"CRITICAL":RED,"HIGH":RED,"MEDIUM":YELLOW,"LOW":GREY,"INFO":BLUE}
    col = c.get(severity, GREY)
    print(f"  {col}[{severity}]{RESET}  {label:<44}  {GREY}{detail}{RESET}")
    time.sleep(0.04)

def step(label, passed, detail=""):
    col = GREEN if passed else RED
    icon = f"{col}[PASS]{RESET}" if passed else f"{col}[FAIL]{RESET}"
    print(f"  {icon}  {label:<44}  {GREY}{detail}{RESET}")
    time.sleep(0.04)

def section(t):
    print(f"\n{BOLD}{BLUE}▶  {t}{RESET}")

banner("SecAI+  |  Episode 48  |  CI/CD AI Security Testing Pipeline")

# ─── Stage 0: Pre-commit Hooks ────────────────────────────────────────────
section("Stage 0 — Pre-Commit Hooks (Developer Local)")

PRE_COMMIT_CHECKS = [
    ("Hardcoded secret scan", True,  "no secrets in staged files"),
    ("AWS key pattern",       True,  "no AWS keys detected"),
    ("Private key / cert",    False, "BLOCKED: id_rsa private key in /config/keys.pem"),
    ("Prohibited API call",   True,  "no eval() or exec() with user input"),
]

blocked_at_precommit = False
for check, passed, detail in PRE_COMMIT_CHECKS:
    step(check, passed, detail)
    if not passed: blocked_at_precommit = True

if blocked_at_precommit:
    print(f"\n  {RED}{BOLD}✘  Commit BLOCKED at pre-commit — developer must remediate before pushing{RESET}")
    print(f"  {GREY}  (Simulating remediation... key removed){RESET}\n")

# ─── Stage 1: SCA — Software Composition Analysis ─────────────────────────
section("Stage 1 — SCA: Software Composition Analysis")

SCA_FINDINGS = [
    {"dep": "requests==2.26.0",      "cve": "CVE-2023-32681", "cvss": 6.1, "reachable": True,  "severity": "MEDIUM"},
    {"dep": "django==3.2.0",         "cve": "CVE-2024-27351", "cvss": 7.5, "reachable": True,  "severity": "HIGH"},
    {"dep": "pillow==9.0.0",         "cve": "CVE-2023-44271", "cvss": 7.5, "reachable": False, "severity": "HIGH"},  # not reachable
    {"dep": "cryptography==38.0.0",  "cve": "CVE-2023-49083", "cvss": 9.1, "reachable": True,  "severity": "CRITICAL"},
    {"dep": "boto3==1.26.0",         "cve": None,             "cvss": 0,   "reachable": True,  "severity": "INFO"},
    {"dep": "sqlalchemy==1.4.0",     "cve": "CVE-2023-39008", "cvss": 5.9, "reachable": True,  "severity": "MEDIUM"},
]

print(f"  {'Dependency':<30} {'CVE':<18} {'CVSS':>5} {'Reachable':>10} {'Risk'}")
print(f"  {'─'*30} {'─'*18} {'─'*5} {'─'*10} {'─'*10}")
sca_critical = 0; sca_high = 0
for f in SCA_FINDINGS:
    if f["cve"] is None:
        print(f"  {GREEN}[CLEAN]{RESET}  {f['dep']:<30}")
        continue
    ai_note = "(not reachable — AI deprioritized)" if not f["reachable"] else ""
    sev = f["severity"] if f["reachable"] else "LOW"
    col = RED if sev in ("CRITICAL","HIGH") else (YELLOW if sev=="MEDIUM" else GREY)
    print(f"  {col}[{sev}]{RESET}  {f['dep']:<28} {f['cve']:<18} {f['cvss']:>5.1f} "
          f"{'yes' if f['reachable'] else 'no':>10}  {GREY}{ai_note}{RESET}")
    if sev == "CRITICAL": sca_critical += 1
    elif sev == "HIGH":   sca_high += 1
    time.sleep(0.04)

print(f"\n  AI SCA: {RED}{sca_critical} CRITICAL{RESET}  {RED}{sca_high} HIGH{RESET}  "
      f"{GREY}(pillow HIGH deprioritized — not reachable in execution path){RESET}")

# ─── Stage 2: SAST — Static Analysis ──────────────────────────────────────
section("Stage 2 — SAST: Static Application Security Testing")

SAST_FINDINGS = [
    {"file": "views/user.py",    "line": 42,  "type": "SQL injection",        "sev": "CRITICAL", "fp": False},
    {"file": "utils/crypto.py",  "line": 17,  "type": "Weak hash (MD5)",      "sev": "HIGH",     "fp": False},
    {"file": "api/upload.py",    "line": 89,  "type": "Path traversal",       "sev": "HIGH",     "fp": False},
    {"file": "config/settings.py","line": 5,  "type": "Debug=True in prod",   "sev": "MEDIUM",   "fp": False},
    {"file": "models/base.py",   "line": 133, "type": "Integer overflow",      "sev": "MEDIUM",   "fp": True},   # AI marked FP
    {"file": "tests/test_auth.py","line": 8,  "type": "Hardcoded test cred",  "sev": "LOW",      "fp": False},
]

sast_blocking = 0
for f in SAST_FINDINGS:
    label = f"{f['file']}:{f['line']} — {f['type']}"
    if f["fp"]:
        finding(label, "INFO", "AI: false positive — test code, safe context")
    else:
        finding(label, f["sev"], "")
        if f["sev"] in ("CRITICAL","HIGH"): sast_blocking += 1

print(f"\n  AI SAST reduced noise: 1 false positive suppressed by context analysis")
print(f"  Blocking findings: {RED}{sast_blocking}{RESET} (CRITICAL/HIGH require resolution)")

# ─── Stage 3: DAST ────────────────────────────────────────────────────────
section("Stage 3 — DAST: Dynamic Application Security Testing")

DAST_RESULTS = [
    ("Auth endpoint /api/login",   "Brute force no lockout",      "HIGH"),
    ("Search /api/search?q=",      "Reflected XSS confirmed",     "HIGH"),
    ("Upload /api/upload",         "Large file — no size limit",  "MEDIUM"),
    ("Admin /api/admin/config",    "No authentication required",  "CRITICAL"),
    ("API /api/users",             "IDOR — access other users",   "HIGH"),
]

dast_critical = 0; dast_high = 0
for endpoint, finding_desc, sev in DAST_RESULTS:
    finding(f"{endpoint}: {finding_desc}", sev, "")
    if sev == "CRITICAL": dast_critical += 1
    elif sev == "HIGH":   dast_high += 1

# ─── Security Gate Evaluation ─────────────────────────────────────────────
section("Security Gate Evaluation — Deployment Decision")

GATE_POLICY = {
    "block_on_critical_sca":   True,   "critical_sca_count": sca_critical,
    "block_on_critical_sast":  True,   "critical_sast_count": sast_blocking,
    "block_on_critical_dast":  True,   "critical_dast_count": dast_critical,
    "block_on_high_threshold": 3,
}

total_high = sca_high + sast_blocking + dast_high
gate_passed = not (sca_critical > 0 or sast_blocking > 0 or dast_critical > 0 or total_high >= 3)

step("Critical SCA finding gate",    sca_critical  == 0, f"{sca_critical} critical SCA finding(s)")
step("Critical SAST finding gate",   sast_blocking == 0, f"{sast_blocking} critical SAST finding(s)")
step("Critical DAST finding gate",   dast_critical == 0, f"{dast_critical} critical DAST finding(s)")
step("High findings threshold (<3)", total_high < 3,     f"{total_high} total HIGH findings")

print(f"\n  {RED if not gate_passed else GREEN}{BOLD}"
      f"{'✘  DEPLOYMENT BLOCKED — security gate failed' if not gate_passed else '✔  GATE PASSED'}{RESET}")

# ─── Regression Comparison ────────────────────────────────────────────────
section("Security Regression Testing — vs Previous Build")

PREVIOUS_BUILD = {"critical": 0, "high": 2, "medium": 3, "sca_critical": 0}
CURRENT_BUILD  = {"critical": sast_blocking + dast_critical, "high": total_high,
                  "medium": 4, "sca_critical": sca_critical}

for sev in ("critical","high","medium","sca_critical"):
    prev = PREVIOUS_BUILD[sev]; curr = CURRENT_BUILD[sev]
    delta = curr - prev
    col   = RED if delta > 0 else (GREEN if delta < 0 else GREY)
    step(f"Regression: {sev}", delta <= 0,
         f"prev={prev}  curr={curr}  {col}Δ={delta:+d}{RESET}")

banner("Episode 48 Summary")
print(f"  Pre-commit blocked: 1 private key  |  SCA: {sca_critical}C/{sca_high}H  |  "
      f"SAST: {sast_blocking}C  |  DAST: {dast_critical}C/{dast_high}H")
print(f"  Gate decision: {RED}BLOCKED{RESET}  |  Regression: {RED}NEW findings vs baseline{RESET}")

print(f"\n{BOLD}{TEAL}Exam Key Concepts — Episode 48{RESET}")
for c, n in [
    ("SCA/SAST/DAST",          "Dependencies / static code / dynamic runtime — three distinct testing types"),
    ("AI reduces FP",          "Contextual analysis vs pattern matching — fewer false blocks"),
    ("Three-part posture",     "Security gates (preventive) + regression (detective) + rollback (corrective)"),
    ("Separation of duties",   "Developers cannot disable their own security gates"),
    ("FP management",          "Overly aggressive gates get bypassed — AI prioritization prevents this"),
]:
    print(f"  {TEAL}•{RESET}  {BOLD}{c:<26}{RESET}  {GREY}{n}{RESET}")

print(f"""
{BOLD}{'─'*66}
Try It — Student Exercise
{'─'*66}{RESET}
1. Fix the cryptography==38.0.0 dependency (set reachable=False) —
   observe how AI SCA deprioritizes it and gate status changes.

2. Set GATE_POLICY["block_on_high_threshold"] to 10 — does the gate
   pass? What risk does raising this threshold create?

3. Simulate a rollback: set CURRENT_BUILD to match PREVIOUS_BUILD
   values and observe regression testing go fully green.

4. Add separation of duties check: if requestor == "developer" and
   action == "modify_gate_policy" → block + require security approval.
{GREY}SecAI+ | CY0-001 | Episode 48{RESET}
""")
