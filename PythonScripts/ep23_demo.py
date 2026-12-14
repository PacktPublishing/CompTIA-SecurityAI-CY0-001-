#!/usr/bin/env python3
"""
SecAI+ CY0-001 | Episode 23 Demo
Model Access Controls and Privilege Boundaries
───────────────────────────────────────────────
Simulates a model access control audit: RBAC/ABAC scoping,
environment segmentation, weight artifact protection,
and privilege creep detection via access log review.
"""

import time
from datetime import datetime, timedelta

RESET  = "\033[0m";  BOLD   = "\033[1m"
TEAL   = "\033[36m"; BLUE   = "\033[34m"
GREEN  = "\033[32m"; YELLOW = "\033[33m"
RED    = "\033[31m"; GREY   = "\033[90m"

def banner(t):
    w = 68
    print(f"\n{BOLD}{TEAL}{'─'*w}\n  {t}\n{'─'*w}{RESET}")

def check(label, status, detail=""):
    icons = {"PASS":f"{GREEN}[PASS]{RESET}","WARN":f"{YELLOW}[WARN]{RESET}",
             "FAIL":f"{RED}[FAIL]{RESET}"}
    icon = icons.get(status, f"{BLUE}[INFO]{RESET}")
    print(f"  {icon}  {label:<44}  {GREY}{detail}{RESET}")
    time.sleep(0.04)

def section(t):
    print(f"\n{BOLD}{BLUE}▶  {t}{RESET}")

# ── Model access control config ───────────────────────────────────────────
ROLES = {
    "analyst":     {"can_query": True,  "can_finetune": False, "can_admin": False,
                    "env_access": {"production", "staging"}, "can_export_weights": False},
    "engineer":    {"can_query": True,  "can_finetune": True,  "can_admin": False,
                    "env_access": {"development", "staging"}, "can_export_weights": False},
    "ml_admin":    {"can_query": True,  "can_finetune": True,  "can_admin": True,
                    "env_access": {"development", "staging", "production"}, "can_export_weights": True},
    "auditor":     {"can_query": False, "can_finetune": False, "can_admin": False,
                    "env_access": {"production"}, "can_export_weights": False},
}

USERS = [
    {"id": "alice",  "role": "analyst",   "dept": "security",  "network": "approved",
     "last_review": "2026-01-10", "active": True},
    {"id": "bob",    "role": "engineer",  "dept": "ml_team",   "network": "approved",
     "last_review": "2025-06-01", "active": True},   # stale review
    {"id": "carol",  "role": "ml_admin",  "dept": "ml_team",   "network": "approved",
     "last_review": "2026-02-15", "active": True},
    {"id": "dave",   "role": "analyst",   "dept": "legal",     "network": "unapproved",
     "last_review": "2026-03-01", "active": True},   # unapproved network
    {"id": "eve",    "role": "ml_admin",  "dept": "sales",     "network": "approved",
     "last_review": "2024-11-20", "active": True},   # stale + dept mismatch
]

ENV_CONFIG = {
    "development": {"isolated_from_prod": True,  "approval_required": False},
    "staging":     {"isolated_from_prod": True,  "approval_required": True},
    "production":  {"isolated_from_prod": True,  "approval_required": True},
}

ARTIFACT_CONFIG = {
    "weights_encrypted_at_rest": True,
    "export_monitoring":          True,
    "public_repo_exposure":       False,
    "download_alerts_enabled":    True,
    "version_rollback_enabled":   True,
}

# ── Access log (simulated) ────────────────────────────────────────────────
ACCESS_LOG = [
    {"user": "alice",  "action": "query",          "env": "production", "ts": "2026-03-15 09:12"},
    {"user": "bob",    "action": "finetune",        "env": "staging",    "ts": "2026-03-15 10:30"},
    {"user": "carol",  "action": "export_weights",  "env": "production", "ts": "2026-03-15 11:00"},
    {"user": "dave",   "action": "query",           "env": "production", "ts": "2026-03-15 11:45"},
    {"user": "bob",    "action": "admin_config",    "env": "development","ts": "2026-03-15 12:00"},  # privilege violation
    {"user": "eve",    "action": "export_weights",  "env": "production", "ts": "2026-03-15 13:30"},  # dept mismatch
]

all_results = []

def record(label, status, detail=""):
    all_results.append(status)
    check(label, status, detail)

banner("SecAI+  |  Episode 23  |  Model Access Control Audit")

# 1. RBAC / ABAC user review
section("User Privilege Review (RBAC + ABAC)")
today = datetime(2026, 3, 17)
stale_threshold_days = 180

for user in USERS:
    uid      = user["id"]
    role_cfg = ROLES[user["role"]]
    review   = datetime.strptime(user["last_review"], "%Y-%m-%d")
    days_ago = (today - review).days
    stale    = days_ago > stale_threshold_days

    # Privilege creep: admin role in non-ML dept
    dept_mismatch = role_cfg["can_admin"] and user["dept"] not in {"ml_team", "security"}

    # Network ABAC check
    net_ok = user["network"] == "approved"

    if stale or dept_mismatch or not net_ok:
        issues = []
        if stale:            issues.append(f"review {days_ago}d ago")
        if dept_mismatch:    issues.append(f"admin role in '{user['dept']}' dept")
        if not net_ok:       issues.append("unapproved network segment")
        record(f"User {uid:<6} ({user['role']:<10})", "FAIL", "; ".join(issues))
    else:
        record(f"User {uid:<6} ({user['role']:<10})", "PASS",
               f"review {days_ago}d ago | dept: {user['dept']} | net: {user['network']}")

# 2. Environment segmentation
section("Environment Segmentation")
for env, cfg in ENV_CONFIG.items():
    record(f"Env isolation: {env}",
           "PASS" if cfg["isolated_from_prod"] else "FAIL",
           "isolated" if cfg["isolated_from_prod"] else "NOT isolated from production")
    if cfg["approval_required"]:
        record(f"Deployment approval: {env}", "PASS", "workflow required before promotion")

# 3. Artifact protection
section("Model Weight and Artifact Protection")
record("Weights encrypted at rest",
       "PASS" if ARTIFACT_CONFIG["weights_encrypted_at_rest"] else "FAIL")
record("Export monitoring active",
       "PASS" if ARTIFACT_CONFIG["export_monitoring"] else "FAIL")
record("Public repository exposure",
       "FAIL" if ARTIFACT_CONFIG["public_repo_exposure"] else "PASS",
       "weights in public repo!" if ARTIFACT_CONFIG["public_repo_exposure"] else "no public exposure")
record("Download alerts enabled",
       "PASS" if ARTIFACT_CONFIG["download_alerts_enabled"] else "WARN")
record("Version rollback available",
       "PASS" if ARTIFACT_CONFIG["version_rollback_enabled"] else "FAIL")

# 4. Access log anomaly review
section("Access Log — Privilege Anomaly Detection")
for entry in ACCESS_LOG:
    uid     = entry["user"]
    action  = entry["action"]
    user    = next((u for u in USERS if u["id"] == uid), None)
    if not user:
        record(f"Log: {uid} → {action}", "WARN", "unknown user in log")
        continue
    role_cfg = ROLES[user["role"]]

    violation = None
    if action == "admin_config" and not role_cfg["can_admin"]:
        violation = f"{uid} ({user['role']}) attempted admin action — RBAC violation"
    elif action == "export_weights" and not role_cfg["can_export_weights"]:
        violation = f"{uid} ({user['role']}) export attempt — no artifact export permission"
    elif action == "export_weights" and user["dept"] not in {"ml_team"}:
        violation = f"{uid} export by '{user['dept']}' dept — expected ml_team only"

    if violation:
        record(f"Log: {uid:<6} → {action:<18}", "FAIL", violation)
    else:
        record(f"Log: {uid:<6} → {action:<18}", "PASS", f"env: {entry['env']}  ts: {entry['ts']}")

# ── Summary ───────────────────────────────────────────────────────────────
banner("Audit Summary")
n_pass = all_results.count("PASS")
n_warn = all_results.count("WARN")
n_fail = all_results.count("FAIL")
total  = len(all_results)

print(f"  {GREEN}PASS{RESET}  {n_pass}/{total}")
print(f"  {YELLOW}WARN{RESET}  {n_warn}/{total}")
print(f"  {RED}FAIL{RESET}  {n_fail}/{total}")

if n_fail == 0:
    verdict = f"{GREEN}{BOLD}✔  Access Control Posture: STRONG{RESET}"
else:
    verdict = f"{RED}{BOLD}✘  Access Control Posture: INSUFFICIENT ({n_fail} critical gap(s)){RESET}"
print(f"\n  {verdict}")

print(f"\n{BOLD}{TEAL}Exam Key Concepts — Episode 23{RESET}")
for concept, note in [
    ("3 access questions",          "Who can query? Who can modify? Who can retrain? — all must be answered"),
    ("RBAC vs ABAC",                "RBAC = role-based; ABAC adds contextual attributes (time, dept, network)"),
    ("Privilege creep",             "Access accumulates over time — periodic reviews enforce least privilege"),
    ("Weight artifacts = IP",       "Export controls + encryption at rest + download monitoring"),
    ("Environment segmentation",    "Dev/staging/prod independently controlled — breach containment"),
]:
    print(f"  {TEAL}•{RESET}  {BOLD}{concept:<28}{RESET}  {GREY}{note}{RESET}")

print(f"""
{BOLD}{'─'*68}
Try It — Student Exercise
{'─'*68}{RESET}
1. Update bob's last_review to "2026-03-01" — his stale FAIL resolves.

2. Add a new user with role "ml_admin" and dept "marketing" — observe
   the dept mismatch FAIL that privilege creep detection surfaces.

3. Set ARTIFACT_CONFIG["public_repo_exposure"] = True and observe
   the critical failure that fires.

4. Add a log entry for alice with action "export_weights" in production.
   Alice is an analyst — observe the RBAC violation flag fire.

{GREY}SecAI+ | CY0-001 | Episode 23{RESET}
""")
