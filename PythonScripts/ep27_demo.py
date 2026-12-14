#!/usr/bin/env python3
"""
SecAI+ CY0-001 | Episode 27 Demo
Encryption Requirements for AI Systems
─────────────────────────────────────
Audits an AI system's encryption posture across all three states:
at rest (datasets, weights, vector DBs), in transit (TLS + mTLS),
and in use (confidential computing). Includes key governance checks.
"""

import time, hashlib
from datetime import datetime, timedelta

RESET  = "\033[0m";  BOLD   = "\033[1m"
TEAL   = "\033[36m"; BLUE   = "\033[34m"
GREEN  = "\033[32m"; YELLOW = "\033[33m"
RED    = "\033[31m"; GREY   = "\033[90m"

def banner(t):
    print(f"\n{BOLD}{TEAL}{'─'*66}\n  {t}\n{'─'*66}{RESET}")

def check(label, status, detail=""):
    icons = {"PASS":f"{GREEN}[PASS]{RESET}", "WARN":f"{YELLOW}[WARN]{RESET}",
             "FAIL":f"{RED}[FAIL]{RESET}"}
    icon = icons.get(status, f"{BLUE}[INFO]{RESET}")
    print(f"  {icon}  {label:<40}  {GREY}{detail}{RESET}")
    time.sleep(0.04)

def section(t):
    print(f"\n{BOLD}{BLUE}▶  {t}{RESET}")

# ── System encryption config ──────────────────────────────────────────────
ASSETS = {
    "training_dataset_v4":  {"encrypted_at_rest": True,  "algo": "AES-256",   "type": "dataset"},
    "vector_embeddings_db": {"encrypted_at_rest": True,  "algo": "AES-256",   "type": "vector_db"},
    "model_weights_v3":     {"encrypted_at_rest": False, "algo": None,        "type": "model"},    # missing
    "fine_tuning_corpus":   {"encrypted_at_rest": True,  "algo": "AES-256",   "type": "dataset"},
    "inference_logs":       {"encrypted_at_rest": False, "algo": None,        "type": "logs"},     # missing
}

CONNECTIONS = {
    "user → inference_api":         {"tls": True,  "mutual_tls": True,  "min_version": "TLS1.3"},
    "inference_api → embed_store":  {"tls": True,  "mutual_tls": True,  "min_version": "TLS1.3"},
    "training_svc → dataset_store": {"tls": True,  "mutual_tls": False, "min_version": "TLS1.2"}, # no mTLS
    "monitoring → model_registry":  {"tls": False, "mutual_tls": False, "min_version": None},     # missing TLS
    "admin → training_cluster":     {"tls": True,  "mutual_tls": True,  "min_version": "TLS1.3"},
}

KEYS = {
    "key_training_v4":    {"last_rotated": "2026-01-10", "co_located_with_data": False,
                           "kms_managed": True,  "revocation_enabled": True},
    "key_model_weights":  {"last_rotated": "2024-08-01", "co_located_with_data": False,
                           "kms_managed": True,  "revocation_enabled": True},  # stale
    "key_finetune":       {"last_rotated": "2026-03-01", "co_located_with_data": True,   # co-located!
                           "kms_managed": False, "revocation_enabled": False},
}

COMPUTE = {
    "inference_gpu_cluster": {"tee_enabled": False, "shared_infra": True},   # multi-tenant, no TEE
    "training_cluster":      {"tee_enabled": True,  "shared_infra": False},
}

all_results = []

def record(label, status, detail=""):
    all_results.append(status)
    check(label, status, detail)

banner("SecAI+  |  Episode 27  |  Encryption Posture Audit")

# 1. Encryption at rest
section("Encryption at Rest")
for asset, cfg in ASSETS.items():
    if cfg["encrypted_at_rest"]:
        record(f"At-rest: {asset:<32}", "PASS", f"algo={cfg['algo']}")
    else:
        record(f"At-rest: {asset:<32}", "FAIL",
               "not encrypted — plaintext at rest; storage compromise = data compromise")

# 2. Encryption in transit
section("Encryption in Transit")
for conn, cfg in CONNECTIONS.items():
    if not cfg["tls"]:
        record(f"Transit: {conn:<38}", "FAIL", "no TLS — plaintext transmission")
    elif not cfg["mutual_tls"]:
        record(f"Transit: {conn:<38}", "WARN",
               f"TLS {cfg['min_version']} — one-way only; mTLS recommended for service-to-service")
    else:
        record(f"Transit: {conn:<38}", "PASS",
               f"mTLS {cfg['min_version']}")

# 3. Key governance
section("Key Management and Governance")
today = datetime(2026, 3, 17)
MAX_KEY_AGE_DAYS = 365

for key_id, key in KEYS.items():
    rotated = datetime.strptime(key["last_rotated"], "%Y-%m-%d")
    age     = (today - rotated).days
    stale   = age > MAX_KEY_AGE_DAYS

    issues = []
    if stale:              issues.append(f"stale ({age}d since rotation)")
    if key["co_located_with_data"]: issues.append("co-located with encrypted data")
    if not key["kms_managed"]:     issues.append("not KMS-managed")
    if not key["revocation_enabled"]: issues.append("revocation disabled")

    if issues:
        record(f"Key: {key_id:<36}", "FAIL", "; ".join(issues))
    else:
        record(f"Key: {key_id:<36}", "PASS",
               f"rotated {age}d ago  kms={key['kms_managed']}  revocable={key['revocation_enabled']}")

# 4. Encryption in use (confidential computing)
section("Encryption in Use — Confidential Computing")
for svc, cfg in COMPUTE.items():
    if cfg["shared_infra"] and not cfg["tee_enabled"]:
        record(f"In-use: {svc:<38}", "FAIL",
               "multi-tenant shared infra without TEE — memory exposure risk")
    elif not cfg["tee_enabled"]:
        record(f"In-use: {svc:<38}", "WARN",
               "dedicated infra but no TEE — insider threat exposure remains")
    else:
        record(f"In-use: {svc:<38}", "PASS", "TEE enabled — memory isolated")

# ── Summary ───────────────────────────────────────────────────────────────
banner("Encryption Audit Summary")
n_pass = all_results.count("PASS"); n_warn = all_results.count("WARN"); n_fail = all_results.count("FAIL")
print(f"  {GREEN}PASS{RESET}  {n_pass}/{len(all_results)}")
print(f"  {YELLOW}WARN{RESET}  {n_warn}/{len(all_results)}")
print(f"  {RED}FAIL{RESET}  {n_fail}/{len(all_results)}")
verdict = (f"{RED}{BOLD}✘  Encryption Posture: INSUFFICIENT ({n_fail} gap(s)){RESET}" if n_fail else
           f"{YELLOW}{BOLD}⚠  Acceptable (warnings need review){RESET}" if n_warn else
           f"{GREEN}{BOLD}✔  Encryption Posture: STRONG{RESET}")
print(f"\n  {verdict}")

print(f"\n{BOLD}{TEAL}Exam Key Concepts — Episode 27{RESET}")
for c, n in [
    ("Three encryption states", "At rest / in transit / in use — each is a distinct testable control"),
    ("Key governance",          "Co-located keys, unrotated keys, no revocation = insufficient posture"),
    ("mTLS",                    "Verifies both client and server — required for internal AI service comms"),
    ("TEE / confidential computing","Protects memory during active processing in shared/cloud infra"),
    ("At-rest exam trigger",    "Readable data on stolen storage = encryption at rest failure"),
]:
    print(f"  {TEAL}•{RESET}  {BOLD}{c:<28}{RESET}  {GREY}{n}{RESET}")

print(f"""
{BOLD}{'─'*66}
Try It — Student Exercise
{'─'*66}{RESET}
1. Set model_weights_v3 encrypted_at_rest = True — FAIL resolves.
2. Enable mutual_tls on training_svc → dataset_store — WARN resolves.
3. Fix key_finetune: set co_located_with_data = False and kms_managed = True.
4. Enable tee_enabled on inference_gpu_cluster — FAIL resolves.
   Goal: full green pass on all four audit sections.
{GREY}SecAI+ | CY0-001 | Episode 27{RESET}
""")


# ══════════════════════════════════════════════════════════════════════════
if __name__ == "__main__" and False:  # Episode 28 — run separately
    pass
# ══════════════════════════════════════════════════════════════════════════
