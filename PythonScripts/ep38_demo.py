#!/usr/bin/env python3
"""
SecAI+ CY0-001 | Episode 38 Demo
Automated Penetration Testing
──────────────────────────────
Simulates AI-assisted recon (OSINT aggregation + attack surface
mapping), intelligent fuzzing (structured input generation),
exploit chaining (multi-step vulnerability path discovery),
and governance authorization checks.
"""

import time, re, itertools

RESET  = "\033[0m";  BOLD   = "\033[1m"
TEAL   = "\033[36m"; BLUE   = "\033[34m"
GREEN  = "\033[32m"; YELLOW = "\033[33m"
RED    = "\033[31m"; GREY   = "\033[90m"

def banner(t):
    print(f"\n{BOLD}{TEAL}{'─'*68}\n  {t}\n{'─'*68}{RESET}")

def finding(label, severity, detail=""):
    colors = {"CRITICAL":RED, "HIGH":RED, "MEDIUM":YELLOW, "LOW":GREY, "INFO":BLUE}
    col = colors.get(severity, GREY)
    print(f"  {col}[{severity}]{RESET}  {label:<44}  {GREY}{detail}{RESET}")
    time.sleep(0.04)

def section(t):
    print(f"\n{BOLD}{BLUE}▶  {t}{RESET}")

banner("SecAI+  |  Episode 38  |  Automated Penetration Testing Simulator")

# ─── Authorization check (must pass before any testing) ───────────────────
section("Authorization and Scope Verification")

ENGAGEMENT = {
    "target_ranges":      ["192.168.10.0/24", "192.168.20.0/24"],
    "excluded_systems":   ["192.168.10.1", "192.168.20.254"],  # routers/infra
    "authorized_by":      "CISO — signed 2026-03-15",
    "testing_window":     "2026-03-17 08:00 to 2026-03-17 18:00",
    "credential_expiry":  "2026-03-17 18:00",
    "rules_of_engagement":"stop if critical service impact detected",
    "scope_verified":     True,
}

for check, val in [
    ("Scope authorization documented", ENGAGEMENT["authorized_by"]),
    ("Target ranges defined",          ", ".join(ENGAGEMENT["target_ranges"])),
    ("Excluded systems defined",       ", ".join(ENGAGEMENT["excluded_systems"])),
    ("Testing window defined",         ENGAGEMENT["testing_window"]),
    ("Credential expiry set",          ENGAGEMENT["credential_expiry"]),
    ("Rules of engagement defined",    ENGAGEMENT["rules_of_engagement"][:50]),
]:
    print(f"  {GREEN}[AUTH]{RESET}  {check:<36}  {GREY}{val}{RESET}")

print(f"\n  {GREEN}{BOLD}✔  Authorization confirmed — proceeding with automated testing{RESET}")

# ─── OSINT Recon / Attack Surface Mapping ─────────────────────────────────
section("AI Reconnaissance — OSINT Attack Surface Mapping")

OSINT_FINDINGS = [
    {"source": "DNS/SubdomainEnum", "finding": "dev.example.com → 192.168.10.55",
     "risk": "MEDIUM", "note": "Development environment exposed on production range"},
    {"source": "Cert Transparency",  "finding": "staging-api.example.com (cert issued 2026-01-10)",
     "risk": "MEDIUM", "note": "Staging environment with valid cert — possible sensitive data"},
    {"source": "GitHub OSINT",       "finding": "API key AKIAIOSFODNN7EXAMPLE in commit a3f9b2c",
     "risk": "CRITICAL","note": "Hardcoded credential in public repository commit history"},
    {"source": "Job Posting OSINT",  "finding": "Job ad references 'Django 4.2, PostgreSQL 15, Kubernetes'",
     "risk": "LOW",    "note": "Technology stack revealed — narrows exploit selection"},
    {"source": "DNS/SubdomainEnum", "finding": "admin.example.com → 192.168.10.100",
     "risk": "HIGH",   "note": "Admin interface potentially externally resolvable"},
    {"source": "Shodan/NetScan",     "finding": "Port 22 (SSH) open on 3 hosts, Port 8080 on 2 hosts",
     "risk": "MEDIUM", "note": "Service exposure confirms attack surface"},
]

for f in OSINT_FINDINGS:
    finding(f"{f['source']}: {f['finding'][:42]}", f["risk"], f["note"][:55])

# ─── Intelligent Fuzzing ──────────────────────────────────────────────────
section("Intelligent Fuzzing — Structure-Aware Input Generation")

TARGET_ENDPOINT = "POST /api/v1/user/login  body: {username, password}"
print(f"  {GREY}Target: {TARGET_ENDPOINT}{RESET}")
print(f"  {GREY}AI learns input structure and generates context-aware mutations:{RESET}\n")

FUZZ_CASES = [
    # (input_type, payload, expected_safe, result_description)
    ("Normal",           '{"username":"alice","password":"test123"}',   True,  "baseline — 200 OK"),
    ("SQLi probe",       '{"username":"admin\'--","password":"x"}',      False, "SQL injection attempt — 500 error revealed stack trace"),
    ("Null byte",        '{"username":"admin\\x00","password":"x"}',     True,  "null byte — handled correctly"),
    ("Oversized field",  '{"username":"A"*4096,"password":"x"}',         False, "buffer — application hung for 8s"),
    ("JSON injection",   '{"username":{"$gt":""},"password":{"$gt":""}}',False, "NoSQL injection — authentication bypassed"),
    ("Unicode bypass",   '{"username":"ａｄｍｉｎ","password":"x"}',      True,  "unicode normalization — rejected correctly"),
    ("Empty credentials",'{"username":"","password":""}',                 True,  "empty fields — proper error returned"),
]

for fuzz_type, payload, safe, desc in FUZZ_CASES:
    status = "INFO" if safe else "HIGH"
    col    = GREEN if safe else RED
    print(f"  {col}{'[SAFE]' if safe else '[VULN]'}{RESET}  "
          f"{fuzz_type:<20}  {GREY}result: {desc}{RESET}")
    time.sleep(0.05)

unsafe = sum(1 for _, _, safe, _ in FUZZ_CASES if not safe)
print(f"\n  Fuzzing: {RED}{unsafe} vulnerabilities triggered{RESET} "
      f"from {len(FUZZ_CASES)} AI-generated test cases")

# ─── Exploit Chaining ─────────────────────────────────────────────────────
section("Exploit Chain Discovery — Multi-Step Attack Path")

print(f"  {GREY}AI identifies sequences of lower-severity vulnerabilities that combine into high-severity paths:{RESET}\n")

CHAIN = [
    ("Step 1", "MEDIUM", "Information disclosure via /api/v1/health endpoint",
     "Reveals internal service names and versions"),
    ("Step 2", "MEDIUM", "Default credentials on dev.example.com admin panel (admin/admin)",
     "Provides read access to staging configuration"),
    ("Step 3", "MEDIUM", "Staging config contains DB connection string for production",
     "Reveals production database credentials"),
    ("Step 4", "CRITICAL","Production DB accessible from staging network segment",
     "CHAIN RESULT: Full production database compromise via 3-step medium-severity path"),
]

for step, severity, action, outcome in CHAIN:
    col = RED if severity == "CRITICAL" else YELLOW
    print(f"  {col}[{step}/{severity}]{RESET}  {action}")
    print(f"              {GREY}→ {outcome}{RESET}\n")
    time.sleep(0.1)

print(f"  {RED}{BOLD}Chain impact: CRITICAL — three MEDIUM findings → full DB compromise{RESET}")
print(f"  {GREY}CVSS alone would not surface this: each step scores ≤7.5 individually{RESET}")

print(f"\n{BOLD}{TEAL}Exam Key Concepts — Episode 38{RESET}")
for c, n in [
    ("Dual-use technology",     "Automated pen testing capabilities mirror adversarial AI techniques (3.1 + 3.2)"),
    ("OSINT sources",           "DNS, cert transparency, GitHub, job postings, social media — know these"),
    ("Intelligent fuzzing",     "AI generates structure-aware inputs — finds more edge cases than random fuzzing"),
    ("Exploit chaining",        "Sequences of medium findings → critical impact — replicates real adversarial logic"),
    ("Authorization governance","Explicit scope + RoE + time-limited creds + structured findings — all required"),
]:
    print(f"  {TEAL}•{RESET}  {BOLD}{c:<26}{RESET}  {GREY}{n}{RESET}")

print(f"""
{BOLD}{'─'*68}
Try It — Student Exercise
{'─'*68}{RESET}
1. Add a new OSINT_FINDINGS entry from "LinkedIn OSINT" revealing
   employee names and roles — what attack does this enable?
2. Add a new fuzz case for  {{"__proto__": {{"admin": true}}}}  (prototype pollution).
3. Extend CHAIN to add a Step 5: "Lateral movement from DB server to
   domain controller via shared service account" — what does this add?
4. Remove "authorized_by" from ENGAGEMENT and add an auth check that
   blocks all testing if authorization is missing.
{GREY}SecAI+ | CY0-001 | Episode 38{RESET}
""")
