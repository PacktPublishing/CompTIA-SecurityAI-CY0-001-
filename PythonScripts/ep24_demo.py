#!/usr/bin/env python3
"""
SecAI+ CY0-001 | Episode 24 Demo
Data Access Controls in AI Systems
────────────────────────────────────
Simulates a data access governance audit: dataset classification,
role-based access, read/write privilege separation, retrieval layer
permissions, and data access logging with anomaly detection.
"""

import time, hashlib
from datetime import datetime

RESET  = "\033[0m";  BOLD   = "\033[1m"
TEAL   = "\033[36m"; BLUE   = "\033[34m"
GREEN  = "\033[32m"; YELLOW = "\033[33m"
RED    = "\033[31m"; GREY   = "\033[90m"

def banner(t):
    w = 68
    print(f"\n{BOLD}{TEAL}{'─'*w}\n  {t}\n{'─'*w}{RESET}")

def check(label, status, detail=""):
    icons = {"PASS":f"{GREEN}[PASS]{RESET}", "WARN":f"{YELLOW}[WARN]{RESET}",
             "FAIL":f"{RED}[FAIL]{RESET}", "INFO":f"{BLUE}[INFO]{RESET}"}
    icon = icons.get(status, icons["INFO"])
    print(f"  {icon}  {label:<44}  {GREY}{detail}{RESET}")
    time.sleep(0.04)

def section(t):
    print(f"\n{BOLD}{BLUE}▶  {t}{RESET}")

# ── Data asset registry ───────────────────────────────────────────────────
DATASETS = {
    "fraud_telemetry":     {"sensitivity": "confidential", "owner_team": "financial_security",
                            "encrypted": True,  "write_approvals_required": True},
    "endpoint_logs":       {"sensitivity": "internal",     "owner_team": "soc",
                            "encrypted": True,  "write_approvals_required": True},
    "public_threat_feed":  {"sensitivity": "public",       "owner_team": "threat_intel",
                            "encrypted": False, "write_approvals_required": False},
    "customer_pii":        {"sensitivity": "restricted",   "owner_team": "compliance",
                            "encrypted": True,  "write_approvals_required": True},
    "model_training_v3":   {"sensitivity": "confidential", "owner_team": "ml_team",
                            "encrypted": True,  "write_approvals_required": True},
}

# ── Role access policy ────────────────────────────────────────────────────
ROLE_POLICY = {
    # role: {sensitivity levels readable, can_write_to_teams}
    "soc_analyst":      {"read_up_to": ["public", "internal"],  "write_teams": []},
    "fraud_analyst":    {"read_up_to": ["public", "internal", "confidential"], "write_teams": []},
    "ml_engineer":      {"read_up_to": ["public", "internal", "confidential"], "write_teams": ["ml_team"]},
    "compliance_admin": {"read_up_to": ["public", "internal", "confidential", "restricted"],
                         "write_teams": ["compliance"]},
    "data_scientist":   {"read_up_to": ["public", "internal", "confidential"], "write_teams": []},
}

SENSITIVITY_ORDER = ["public", "internal", "confidential", "restricted"]

def can_read(role: str, sensitivity: str) -> bool:
    policy = ROLE_POLICY.get(role, {})
    allowed = policy.get("read_up_to", [])
    return sensitivity in allowed

def can_write(role: str, owner_team: str) -> bool:
    policy = ROLE_POLICY.get(role, {})
    return owner_team in policy.get("write_teams", [])

# ── RAG retrieval simulation ──────────────────────────────────────────────
RAG_DOCUMENTS = [
    {"doc_id": "doc_001", "title": "Q1 Fraud Patterns",    "sensitivity": "confidential", "corpus": "fraud"},
    {"doc_id": "doc_002", "title": "CVE Feed 2026-Q1",     "sensitivity": "public",       "corpus": "threat_intel"},
    {"doc_id": "doc_003", "title": "Customer PII Archive",  "sensitivity": "restricted",   "corpus": "compliance"},
    {"doc_id": "doc_004", "title": "Network Baseline Stats","sensitivity": "internal",     "corpus": "soc"},
]

def retrieval_gate(role: str, query_corpus: str) -> list:
    """Return only documents the role can access from the queried corpus."""
    accessible = []
    overreach  = []
    for doc in RAG_DOCUMENTS:
        if doc["corpus"] != query_corpus:
            continue
        if can_read(role, doc["sensitivity"]):
            accessible.append(doc)
        else:
            overreach.append(doc)
    return accessible, overreach

# ── Access log ────────────────────────────────────────────────────────────
ACCESS_LOG = []

def log_access(user, role, dataset, action, allowed):
    entry = {
        "ts": datetime.now().strftime("%H:%M:%S"),
        "user": user, "role": role, "dataset": dataset,
        "action": action, "allowed": allowed,
        "hash": hashlib.sha256(f"{user}{dataset}{action}".encode()).hexdigest()[:12],
    }
    ACCESS_LOG.append(entry)
    return entry

# ── Run audit ─────────────────────────────────────────────────────────────
all_results = []

def record(label, status, detail=""):
    all_results.append(status)
    check(label, status, detail)

banner("SecAI+  |  Episode 24  |  Data Access Control Audit")

# 1. Dataset classification & encryption review
section("Dataset Classification and Encryption")
for ds_name, ds in DATASETS.items():
    s = ds["sensitivity"]
    enc_required = s in ("confidential", "restricted")
    enc_ok = ds["encrypted"] or not enc_required
    record(f"Dataset: {ds_name:<28}",
           "PASS" if enc_ok else "FAIL",
           f"sensitivity={s}  encrypted={ds['encrypted']}  write_approval={ds['write_approvals_required']}")

# 2. Role-based read access checks
section("Role-Based Read Access Enforcement")
TEST_ACCESS = [
    ("alice", "soc_analyst",    "fraud_telemetry",   "read"),
    ("bob",   "fraud_analyst",  "fraud_telemetry",   "read"),
    ("carol", "ml_engineer",    "model_training_v3", "write"),
    ("dave",  "soc_analyst",    "customer_pii",      "read"),   # should fail
    ("eve",   "data_scientist", "model_training_v3", "write"),  # should fail
    ("frank", "compliance_admin","customer_pii",     "read"),
]

for user, role, dataset, action in TEST_ACCESS:
    ds = DATASETS.get(dataset, {})
    if action == "read":
        allowed = can_read(role, ds.get("sensitivity", ""))
    else:
        allowed = can_write(role, ds.get("owner_team", ""))
        if allowed and ds.get("write_approvals_required"):
            pass  # still allowed but would need approval workflow
    entry = log_access(user, role, dataset, action, allowed)
    record(f"{user:<6} ({role:<18}) → {action} {dataset}",
           "PASS" if allowed else "FAIL",
           "allowed" if allowed else "ACCESS DENIED — insufficient privilege")

# 3. Retrieval layer (RAG) access gate
section("Retrieval Layer (RAG) Access Governance")
RAG_QUERIES = [
    ("alice", "soc_analyst",    "soc"),
    ("bob",   "fraud_analyst",  "fraud"),
    ("dave",  "soc_analyst",    "compliance"),   # overreach attempt
]

for user, role, corpus in RAG_QUERIES:
    accessible, overreach = retrieval_gate(role, corpus)
    if overreach:
        record(f"RAG: {user:<6} ({role:<18}) → {corpus} corpus",
               "WARN",
               f"{len(overreach)} doc(s) blocked (sensitivity overreach): "
               f"{[d['title'] for d in overreach]}")
        log_access(user, role, f"rag:{corpus}", "retrieval", False)
    else:
        record(f"RAG: {user:<6} ({role:<18}) → {corpus} corpus",
               "PASS",
               f"{len(accessible)} doc(s) accessible")
        log_access(user, role, f"rag:{corpus}", "retrieval", True)

# 4. Anomaly detection on access log
section("Access Log Anomaly Detection")
denied_counts = {}
for entry in ACCESS_LOG:
    if not entry["allowed"]:
        denied_counts[entry["user"]] = denied_counts.get(entry["user"], 0) + 1

for user, count in denied_counts.items():
    record(f"Denied access count: {user}",
           "FAIL" if count >= 2 else "WARN",
           f"{count} denied attempt(s) — potential reconnaissance")

if not denied_counts:
    record("Access log anomaly scan", "PASS", "no repeated denied access patterns")

# ── Summary ───────────────────────────────────────────────────────────────
banner("Audit Summary")
n_pass = all_results.count("PASS")
n_warn = all_results.count("WARN")
n_fail = all_results.count("FAIL")
total  = len(all_results)
print(f"  {GREEN}PASS{RESET}  {n_pass}/{total}")
print(f"  {YELLOW}WARN{RESET}  {n_warn}/{total}")
print(f"  {RED}FAIL{RESET}  {n_fail}/{total}")

verdict = (f"{RED}{BOLD}✘  Data Access Posture: INSUFFICIENT ({n_fail} critical gap(s)){RESET}"
           if n_fail else
           f"{YELLOW}{BOLD}⚠  Data Access Posture: ACCEPTABLE (warnings need review){RESET}"
           if n_warn else
           f"{GREEN}{BOLD}✔  Data Access Posture: STRONG{RESET}")
print(f"\n  {verdict}")

print(f"\n  {BOLD}Access Log (last 8 entries):{RESET}")
for e in ACCESS_LOG[-8:]:
    col = GREEN if e["allowed"] else RED
    print(f"  {col}{'OK' if e['allowed'] else 'DENY':4}{RESET}  "
          f"{e['ts']}  {e['user']:<6}  {e['role']:<18}  "
          f"{e['dataset']:<28}  [{e['action']}]  hash:{e['hash']}")

print(f"\n{BOLD}{TEAL}Exam Key Concepts — Episode 24{RESET}")
for c, n in [
    ("Data ≠ model access",    "Evaluate both independently — a model can be secure while data layer is exposed"),
    ("RAG overreach",          "Vector DB leakage is a retrieval-layer failure, not a model guardrail failure"),
    ("Read/write separation",  "Dataset-level least privilege: many may read, very few may write"),
    ("Inference-time overreach","User retrieves docs beyond clearance via query = retrieval governance failure"),
    ("Anomaly detection",      "Repeated denied access = reconnaissance signal in data access logs"),
]:
    print(f"  {TEAL}•{RESET}  {BOLD}{c:<28}{RESET}  {GREY}{n}{RESET}")

print(f"""
{BOLD}{'─'*68}
Try It — Student Exercise
{'─'*68}{RESET}
1. Add "restricted" to fraud_analyst read_up_to — what compliance risk does that introduce?

2. Give data_scientist write access to ml_team datasets and rerun —
   observe the write FAIL resolve, then consider: should this be allowed?

3. Add a new dataset "executive_comms" with sensitivity "restricted"
   and encrypted = False — observe the classification audit FAIL.

4. Simulate a reconnaissance scenario: add 3 denied log entries for
   the same user and watch the anomaly detection trigger FAIL.

{GREY}SecAI+ | CY0-001 | Episode 24{RESET}
""")
