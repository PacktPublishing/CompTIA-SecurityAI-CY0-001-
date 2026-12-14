#!/usr/bin/env python3
"""
SecAI+ CY0-001 | Episode 22 Demo
Endpoint Protection and API Security for AI Systems
────────────────────────────────────────────────────
Simulates an AI API security audit: authentication strength,
authorization scoping, TLS enforcement, endpoint enumeration
resistance, and monitoring integration checks.
"""

import time, hashlib

RESET  = "\033[0m";  BOLD   = "\033[1m"
TEAL   = "\033[36m"; BLUE   = "\033[34m"
GREEN  = "\033[32m"; YELLOW = "\033[33m"
RED    = "\033[31m"; GREY   = "\033[90m"

def banner(t):
    w = 66
    print(f"\n{BOLD}{TEAL}{'─'*w}\n  {t}\n{'─'*w}{RESET}")

def check(label, status, detail=""):
    icons = {"PASS":f"{GREEN}[PASS]{RESET}","WARN":f"{YELLOW}[WARN]{RESET}",
             "FAIL":f"{RED}[FAIL]{RESET}","INFO":f"{BLUE}[INFO]{RESET}"}
    icon = icons.get(status, icons["INFO"])
    print(f"  {icon}  {label:<42}  {GREY}{detail}{RESET}")
    time.sleep(0.05)

def section(t):
    print(f"\n{BOLD}{BLUE}▶  {t}{RESET}")

# ── Mock AI API deployment config ─────────────────────────────────────────
API_CONFIG = {
    "endpoints": {
        "/v1/inference":      {"auth": "api_key",   "tls": True,  "scopes": ["inference"]},
        "/v1/finetune":       {"auth": "oauth2",    "tls": True,  "scopes": ["admin", "engineer"]},
        "/v1/admin/config":   {"auth": "none",      "tls": False, "scopes": []},        # misconfigured
        "/v1/models/weights": {"auth": "api_key",   "tls": True,  "scopes": ["admin"]},
        "/v1/internal/ping":  {"auth": "none",      "tls": False, "scopes": []},        # exposed internal
    },
    "auth_methods": {
        "none":    {"strength": 0, "has_expiry": False, "has_revocation": False},
        "api_key": {"strength": 2, "has_expiry": False, "has_revocation": True},
        "oauth2":  {"strength": 4, "has_expiry": True,  "has_revocation": True},
        "mtls":    {"strength": 5, "has_expiry": True,  "has_revocation": True},
    },
    "monitoring": {
        "telemetry_enabled":   True,
        "siem_integration":    False,   # missing
        "anomaly_detection":   True,
        "incident_playbooks":  False,   # missing
        "log_retention_days":  90,
    },
    "tls_policy": {
        "min_version":         "TLS1.2",
        "cert_pinning":        False,
        "internal_tls":        False,   # internal traffic not encrypted
    },
}

# ── Audit checks ──────────────────────────────────────────────────────────
all_results = []

def record(label, status, detail=""):
    all_results.append(status)
    check(label, status, detail)

banner("SecAI+  |  Episode 22  |  AI API Security Audit")

# 1. Endpoint authentication audit
section("Authentication and Identity Enforcement")
for path, cfg in API_CONFIG["endpoints"].items():
    auth = cfg["auth"]
    strength = API_CONFIG["auth_methods"][auth]["strength"]
    if strength == 0:
        record(f"Auth: {path}", "FAIL", "no authentication — anonymous access permitted")
    elif strength < 3:
        record(f"Auth: {path}", "WARN", f"{auth} — no expiry; key leak = persistent exposure")
    else:
        record(f"Auth: {path}", "PASS", f"{auth} (strength {strength}/5)")

# 2. Authorization / scope audit
section("Authorization and Least Privilege")
for path, cfg in API_CONFIG["endpoints"].items():
    scopes = cfg["scopes"]
    if not scopes and cfg["auth"] == "none":
        record(f"Scope: {path}", "FAIL", "no scopes defined — unrestricted access")
    elif "admin" in scopes and "inference" in scopes:
        record(f"Scope: {path}", "WARN", "admin and inference scopes combined — least privilege violated")
    elif scopes:
        record(f"Scope: {path}", "PASS", f"scopes: {', '.join(scopes)}")
    else:
        record(f"Scope: {path}", "WARN", "no scopes — capability unbounded")

# 3. TLS / transport encryption
section("Transport Layer Protection")
for path, cfg in API_CONFIG["endpoints"].items():
    if not cfg["tls"]:
        record(f"TLS: {path}", "FAIL", "plaintext traffic — confidentiality not enforced")
    else:
        record(f"TLS: {path}", "PASS", "TLS enforced")

internal_tls = API_CONFIG["tls_policy"]["internal_tls"]
record("Internal traffic TLS",
       "PASS" if internal_tls else "FAIL",
       "internal API traffic is not encrypted" if not internal_tls else "encrypted")

record("Certificate pinning",
       "PASS" if API_CONFIG["tls_policy"]["cert_pinning"] else "WARN",
       "not enforced — MitM harder to detect" if not API_CONFIG["tls_policy"]["cert_pinning"] else "")

record("Minimum TLS version",
       "PASS" if API_CONFIG["tls_policy"]["min_version"] >= "TLS1.2" else "FAIL",
       API_CONFIG["tls_policy"]["min_version"])

# 4. Monitoring and incident response
section("Monitoring, Logging, and Incident Response")
mon = API_CONFIG["monitoring"]
record("Usage telemetry",       "PASS" if mon["telemetry_enabled"] else "FAIL")
record("SIEM integration",      "PASS" if mon["siem_integration"] else "FAIL",
       "no correlation with identity or network telemetry" if not mon["siem_integration"] else "")
record("Anomaly detection",     "PASS" if mon["anomaly_detection"] else "WARN")
record("Incident playbooks",    "PASS" if mon["incident_playbooks"] else "WARN",
       "alerts fire but no containment procedures defined" if not mon["incident_playbooks"] else "")
record("Log retention",         "PASS" if mon["log_retention_days"] >= 90 else "WARN",
       f"{mon['log_retention_days']} days")

# ── Summary ───────────────────────────────────────────────────────────────
banner("Audit Summary")
n_pass = all_results.count("PASS")
n_warn = all_results.count("WARN")
n_fail = all_results.count("FAIL")
total  = len(all_results)

print(f"  {GREEN}PASS{RESET}  {n_pass}/{total}")
print(f"  {YELLOW}WARN{RESET}  {n_warn}/{total}")
print(f"  {RED}FAIL{RESET}  {n_fail}/{total}")

if n_fail == 0 and n_warn == 0:
    verdict = f"{GREEN}{BOLD}✔  API Security Posture: STRONG{RESET}"
elif n_fail == 0:
    verdict = f"{YELLOW}{BOLD}⚠  API Security Posture: ACCEPTABLE (warnings require remediation){RESET}"
else:
    verdict = f"{RED}{BOLD}✘  API Security Posture: INSUFFICIENT ({n_fail} critical gap(s)){RESET}"
print(f"\n  {verdict}")

print(f"\n{BOLD}{TEAL}Exam Key Concepts — Episode 22{RESET}")
for concept, note in [
    ("AI endpoints = critical infra",    "Same rigor as financial or identity APIs"),
    ("Auth + authz both required",       "One without the other is an incomplete control"),
    ("Zero Trust for internal traffic",  "Internal APIs must be TLS-encrypted — no safe network assumption"),
    ("Least privilege for AI APIs",      "Inference ≠ fine-tuning ≠ admin — independent scopes required"),
    ("SIEM integration required",        "Isolated endpoint logging without correlation = detection blind spot"),
]:
    print(f"  {TEAL}•{RESET}  {BOLD}{concept:<34}{RESET}  {GREY}{note}{RESET}")

print(f"""
{BOLD}{'─'*66}
Try It — Student Exercise
{'─'*66}{RESET}
1. Fix /v1/admin/config: set auth = "oauth2" and tls = True.
   Re-run and observe the FAIL checks resolve.

2. Set siem_integration = True and incident_playbooks = True.
   The monitoring section should go fully green.

3. Set internal_tls = True in tls_policy.
   The internal traffic FAIL should resolve.

4. Add a new endpoint /v1/batch with auth = "none" and tls = False.
   Watch the audit surface two new FAIL items automatically.

{GREY}SecAI+ | CY0-001 | Episode 22{RESET}
""")
