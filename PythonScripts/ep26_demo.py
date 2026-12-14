#!/usr/bin/env python3
"""
SecAI+ CY0-001 | Episode 26 Demo
Network and Infrastructure-Level Access Controls for AI Systems
────────────────────────────────────────────────────────────────
Simulates AI infrastructure network segmentation: zone definitions,
service-to-service authentication, east-west traffic policy enforcement,
micro-segmentation rules, and IaC change audit.
"""

import time

RESET  = "\033[0m";  BOLD   = "\033[1m"
TEAL   = "\033[36m"; BLUE   = "\033[34m"
GREEN  = "\033[32m"; YELLOW = "\033[33m"
RED    = "\033[31m"; GREY   = "\033[90m"

def banner(t):
    w = 68
    print(f"\n{BOLD}{TEAL}{'─'*w}\n  {t}\n{'─'*w}{RESET}")

def check(label, status, detail=""):
    icons = {"PASS":f"{GREEN}[PASS]{RESET}", "WARN":f"{YELLOW}[WARN]{RESET}",
             "FAIL":f"{RED}[FAIL]{RESET}"}
    icon = icons.get(status, f"{BLUE}[INFO]{RESET}")
    print(f"  {icon}  {label:<44}  {GREY}{detail}{RESET}")
    time.sleep(0.04)

def section(t):
    print(f"\n{BOLD}{BLUE}▶  {t}{RESET}")

# ── Infrastructure zones ──────────────────────────────────────────────────
ZONES = {
    "inference_api":      {"type": "inference",   "public_facing": True,  "zone": "dmz"},
    "embedding_store":    {"type": "data",         "public_facing": False, "zone": "internal_data"},
    "training_cluster":   {"type": "training",     "public_facing": False, "zone": "training_isolated"},
    "raw_dataset_storage":{"type": "data",         "public_facing": False, "zone": "training_isolated"},
    "model_registry":     {"type": "artifact",     "public_facing": False, "zone": "internal_ops"},
    "monitoring_svc":     {"type": "monitoring",   "public_facing": False, "zone": "internal_ops"},
    "admin_console":      {"type": "admin",        "public_facing": False, "zone": "admin_restricted"},
}

# ── Micro-segmentation policy: allowed (source, dest) pairs ──────────────
ALLOWED_FLOWS = {
    ("inference_api",    "embedding_store"),
    ("inference_api",    "monitoring_svc"),
    ("training_cluster", "raw_dataset_storage"),
    ("training_cluster", "model_registry"),
    ("monitoring_svc",   "model_registry"),
    ("admin_console",    "model_registry"),
    ("admin_console",    "training_cluster"),
}

# ── Service auth config ───────────────────────────────────────────────────
SERVICE_AUTH = {
    "inference_api":       {"method": "mtls",   "short_lived_creds": True},
    "embedding_store":     {"method": "mtls",   "short_lived_creds": True},
    "training_cluster":    {"method": "mtls",   "short_lived_creds": True},
    "raw_dataset_storage": {"method": "api_key","short_lived_creds": False},  # weak
    "model_registry":      {"method": "mtls",   "short_lived_creds": True},
    "monitoring_svc":      {"method": "none",   "short_lived_creds": False},  # missing auth
    "admin_console":       {"method": "oauth2", "short_lived_creds": True},
}

# ── IaC change log ────────────────────────────────────────────────────────
IaC_CHANGES = [
    {"id": "chg-001", "resource": "inference_api_sg",  "approved": True,  "reviewer": "sec_team",
     "ts": "2026-03-15"},
    {"id": "chg-002", "resource": "training_zone_acl", "approved": True,  "reviewer": "infra_lead",
     "ts": "2026-03-15"},
    {"id": "chg-003", "resource": "monitoring_firewall","approved": False, "reviewer": None,
     "ts": "2026-03-16"},   # undocumented change
    {"id": "chg-004", "resource": "admin_console_acl", "approved": True,  "reviewer": "ciso",
     "ts": "2026-03-16"},
]

all_results = []

def record(label, status, detail=""):
    all_results.append(status)
    check(label, status, detail)

banner("SecAI+  |  Episode 26  |  AI Infrastructure Network Audit")

# 1. Zone segmentation: public-facing services
section("Zone Segmentation and Public Exposure")
for svc, cfg in ZONES.items():
    if cfg["public_facing"] and cfg["zone"] != "dmz":
        record(f"Zone check: {svc:<24}", "FAIL",
               f"public-facing service in zone '{cfg['zone']}' — should be in DMZ")
    elif cfg["public_facing"]:
        record(f"Zone check: {svc:<24}", "PASS", f"public-facing, correctly in DMZ")
    else:
        record(f"Zone check: {svc:<24}", "PASS",
               f"internal, zone='{cfg['zone']}'")

# 2. Service-to-service auth (Zero Trust)
section("Service-to-Service Authentication (Zero Trust)")
for svc, auth in SERVICE_AUTH.items():
    if auth["method"] == "none":
        record(f"Auth: {svc:<30}", "FAIL", "no authentication — Zero Trust violation")
    elif auth["method"] == "api_key" and not auth["short_lived_creds"]:
        record(f"Auth: {svc:<30}", "WARN",
               "static API key — no expiry; key compromise = persistent access")
    else:
        record(f"Auth: {svc:<30}", "PASS",
               f"method={auth['method']}  short_lived={auth['short_lived_creds']}")

# 3. East-west micro-segmentation policy test
section("East-West Traffic Micro-Segmentation")
TRAFFIC_ATTEMPTS = [
    ("inference_api",    "embedding_store"),      # allowed
    ("inference_api",    "raw_dataset_storage"),  # should be blocked
    ("training_cluster", "raw_dataset_storage"),  # allowed
    ("training_cluster", "admin_console"),        # should be blocked
    ("monitoring_svc",   "model_registry"),       # allowed
    ("inference_api",    "admin_console"),         # should be blocked
]

for src, dst in TRAFFIC_ATTEMPTS:
    allowed = (src, dst) in ALLOWED_FLOWS
    record(f"Flow: {src:<22} → {dst}",
           "PASS" if allowed else "FAIL",
           "permitted" if allowed else "BLOCKED — not in micro-seg policy")

# 4. IaC change governance
section("Infrastructure as Code Change Governance")
for chg in IaC_CHANGES:
    if not chg["approved"]:
        record(f"IaC change {chg['id']}: {chg['resource']:<28}", "FAIL",
               f"undocumented change on {chg['ts']} — no reviewer on record")
    else:
        record(f"IaC change {chg['id']}: {chg['resource']:<28}", "PASS",
               f"approved by {chg['reviewer']} on {chg['ts']}")

# ── Summary ───────────────────────────────────────────────────────────────
banner("Infrastructure Audit Summary")
n_pass = all_results.count("PASS")
n_warn = all_results.count("WARN")
n_fail = all_results.count("FAIL")
print(f"  {GREEN}PASS{RESET}  {n_pass}/{len(all_results)}")
print(f"  {YELLOW}WARN{RESET}  {n_warn}/{len(all_results)}")
print(f"  {RED}FAIL{RESET}  {n_fail}/{len(all_results)}")
verdict = (f"{RED}{BOLD}✘  Infrastructure Posture: INSUFFICIENT ({n_fail} gap(s)){RESET}"
           if n_fail else
           f"{YELLOW}{BOLD}⚠  Infrastructure Posture: ACCEPTABLE{RESET}"
           if n_warn else
           f"{GREEN}{BOLD}✔  Infrastructure Posture: STRONG{RESET}")
print(f"\n  {verdict}")

print(f"\n{BOLD}{TEAL}Exam Key Concepts — Episode 26{RESET}")
for c, n in [
    ("East-west blind spot",  "Internal AI component traffic is under-monitored — lateral movement exploits this"),
    ("Zero Trust internally", "Internal services must authenticate — no implicit trust"),
    ("Training/inference sep","Dev experiment affecting production = infrastructure separation failure"),
    ("Micro-segmentation",    "Policy between individual workloads — coarser zones leave intra-zone paths open"),
    ("IaC change governance", "Undocumented infra changes creating vulnerabilities = change control failure"),
]:
    print(f"  {TEAL}•{RESET}  {BOLD}{c:<26}{RESET}  {GREY}{n}{RESET}")

print(f"""
{BOLD}{'─'*68}
Try It — Student Exercise
{'─'*68}{RESET}
1. Fix monitoring_svc: set method = "mtls" and short_lived_creds = True.
   Observe the Zero Trust FAIL resolve.

2. Add ("inference_api", "raw_dataset_storage") to ALLOWED_FLOWS and
   consider what security risk this creates.

3. Mark chg-003 as approved with reviewer = "infra_lead" — the IaC
   FAIL should resolve.

4. Move "embedding_store" to zone = "dmz" and public_facing = True.
   Observe the new zone segmentation FAIL it surfaces.

{GREY}SecAI+ | CY0-001 | Episode 26{RESET}
""")
