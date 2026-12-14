#!/usr/bin/env python3
"""
SecAI+ CY0-001 | Episode 46 Demo
Low-Code and No-Code Automation
─────────────────────────────────
Simulates four security automation workflows (alert triage,
phishing response, vuln management, compliance reporting),
shadow automation detection, governance audit, and
AI-integrated workflow decision routing.
"""

import time

RESET  = "\033[0m";  BOLD   = "\033[1m"
TEAL   = "\033[36m"; BLUE   = "\033[34m"
GREEN  = "\033[32m"; YELLOW = "\033[33m"
RED    = "\033[31m"; GREY   = "\033[90m"

def banner(t):
    print(f"\n{BOLD}{TEAL}{'─'*66}\n  {t}\n{'─'*66}{RESET}")

def wf_step(step_num, action, result, auto=True):
    tag = f"{TEAL}[AUTO]{RESET}" if auto else f"{YELLOW}[HITL]{RESET}"
    print(f"  {tag}  Step {step_num}: {action:<38}  {GREY}→ {result}{RESET}")
    time.sleep(0.04)

def show(label, status, detail=""):
    icons = {"PASS":f"{GREEN}[PASS]{RESET}", "FAIL":f"{RED}[FAIL]{RESET}",
             "WARN":f"{YELLOW}[WARN]{RESET}", "SHADOW":f"{RED}[SHADOW]{RESET}"}
    icon = icons.get(status, f"{BLUE}[INFO]{RESET}")
    print(f"  {icon}  {label:<44}  {GREY}{detail}{RESET}")
    time.sleep(0.04)

def section(t):
    print(f"\n{BOLD}{BLUE}▶  {t}{RESET}")

banner("SecAI+  |  Episode 46  |  Low-Code / No-Code Security Automation")

# ─── 4 Use Case Workflows ──────────────────────────────────────────────────
section("Workflow 1 — Alert Triage Automation")
print(f"  {GREY}Trigger: SIEM alert — suspicious PowerShell on WORKSTATION-04{RESET}")
wf_step(1, "Receive alert from SIEM",              "alert_id=A2026-0847 ingested")
wf_step(2, "Enrich with threat intelligence",      "IOC lookup: 185.220.101.5 = TOR exit node")
wf_step(3, "AI classify alert severity",           "AI: HIGH — lateral movement indicators")
wf_step(4, "Query asset criticality",              "WORKSTATION-04 = finance_team / HIGH criticality")
wf_step(5, "Route to appropriate analyst",         "→ tier2_soc queue, P1 priority, SLA: 2h")
wf_step(6, "Create enriched ticket",               "INC-2026-0312 created with full context")
print(f"  {GREEN}Result: analyst receives pre-enriched P1 ticket instead of raw alert{RESET}")

section("Workflow 2 — Phishing Response Automation")
print(f"  {GREY}Trigger: analyst reports suspicious email via button{RESET}")
wf_step(1, "Receive reported email",               "raw email headers + body extracted")
wf_step(2, "Extract URLs and attachments",         "3 URLs, 1 attachment identified")
wf_step(3, "Submit to sandbox detonation",         "sandbox_id=SB-20260317-091")
wf_step(4, "Domain reputation lookup",             "evil-payloads.xyz: MALICIOUS (TI feed)")
wf_step(5, "Block domain at email gateway",        "evil-payloads.xyz added to block list", auto=False)
wf_step(6, "Search mailboxes for same sender",     "47 additional recipients identified")
wf_step(7, "Create incident + notify security",    "INC-2026-0313 created, team notified")
print(f"  {GREEN}Result: 47 at-risk accounts identified and protected in <4 minutes{RESET}")

section("Workflow 3 — Vulnerability Management Automation")
print(f"  {GREY}Trigger: scheduled weekly vulnerability scan completed{RESET}")
wf_step(1, "Receive scan results",                 "2,847 findings from scanner")
wf_step(2, "AI-enrich with CVSS + exploitability", "cross-reference NVD, EPSS scores")
wf_step(3, "Query asset criticality and exposure", "asset inventory + network topology")
wf_step(4, "AI generate risk-adjusted priority",   "ranked list: 12 CRITICAL, 84 HIGH")
wf_step(5, "Create remediation tickets by team",   "tickets auto-assigned by asset owner")
wf_step(6, "Notify patch owners with deadline",    "SLA per priority: CRITICAL=24h HIGH=7d")
print(f"  {GREEN}Result: 12 critical findings with owner + SLA — analyst reviews ranked list{RESET}")

section("Workflow 4 — Compliance Reporting Automation")
print(f"  {GREY}Trigger: monthly SOC 2 control status report due{RESET}")
wf_step(1, "Query control status from SIEM/tools", "28 controls queried automatically")
wf_step(2, "Check patch compliance metrics",       "96.2% patched within SLA")
wf_step(3, "Retrieve access review completion",    "last review: 2026-03-01 ✓")
wf_step(4, "AI draft compliance narrative",        "summary generated for each control")
wf_step(5, "Route to security manager for review", "draft report sent for human approval", auto=False)
wf_step(6, "Generate final report",                "PDF + CSV exported to compliance portal")
print(f"  {GREEN}Result: 3-hour manual report → 12-minute automated workflow{RESET}")

# ─── Shadow Automation Detection ──────────────────────────────────────────
section("Shadow Automation Detection")

AUTOMATION_REGISTRY = [
    {"name": "alert_triage_v2",      "team": "soc",       "approved": True,  "last_reviewed": "2026-02-01"},
    {"name": "phishing_response_v1", "team": "soc",       "approved": True,  "last_reviewed": "2026-01-15"},
    {"name": "custom_ip_block",      "team": "ops",       "approved": False, "last_reviewed": None},  # shadow!
    {"name": "vuln_mgmt_v3",         "team": "seceng",    "approved": True,  "last_reviewed": "2026-03-01"},
    {"name": "auto_user_disable",    "team": "unknown",   "approved": False, "last_reviewed": None},  # shadow!
    {"name": "compliance_report_v1", "team": "compliance","approved": True,  "last_reviewed": "2026-02-20"},
]

shadow_found = 0
for wf in AUTOMATION_REGISTRY:
    if not wf["approved"]:
        shadow_found += 1
        show(f"Workflow: {wf['name']}", "SHADOW",
             f"team={wf['team']}  no approval on record — SHADOW AUTOMATION")
    else:
        show(f"Workflow: {wf['name']}", "PASS",
             f"approved  team={wf['team']}  reviewed={wf['last_reviewed']}")

if shadow_found:
    print(f"\n  {RED}{BOLD}Shadow automation found: {shadow_found} unauthorized workflow(s) operating outside governance{RESET}")

# ─── Governance Audit ──────────────────────────────────────────────────────
section("Governance Audit")
GOVERNANCE = [
    ("Workflow approval process documented",        True),
    ("Change management applied to workflows",      True),
    ("Automation service accounts least-privilege", True),
    ("Audit logging enabled for all actions",       True),
    ("Shadow automation scanning active",           True),
    ("HITL configured for high-impact steps",       True),
    ("Vendor data processing agreement signed",     False),  # gap
]
for label, ok in GOVERNANCE:
    show(label[:50], "PASS" if ok else "FAIL",
         "compliant" if ok else "GOVERNANCE GAP — vendor DPA missing")

print(f"\n{BOLD}{TEAL}Exam Key Concepts — Episode 46{RESET}")
for c, n in [
    ("Low-code vs no-code",   "Low-code=visual/technical connectors; no-code=NL/wizard driven"),
    ("Four use cases",        "Alert triage, phishing response, vuln management, compliance reporting"),
    ("Shadow automation",     "Unauthorized workflows outside IT governance — same risk as shadow AI"),
    ("Governance controls",   "Change management + least-privilege accounts + audit logging"),
    ("AI + HITL",             "AI-integrated workflows require HITL for high-impact automated actions"),
]:
    print(f"  {TEAL}•{RESET}  {BOLD}{c:<26}{RESET}  {GREY}{n}{RESET}")

print(f"""
{BOLD}{'─'*66}
Try It — Student Exercise
{'─'*66}{RESET}
1. Add a new workflow "auto_firewall_block" without approval — observe
   shadow automation detection flag it.

2. In Workflow 2, change step 5 (block domain) to auto=True and consider:
   what governance risk does removing HITL from this step create?

3. Add a new workflow that processes customer PII for compliance
   reporting and set approved=True — what additional governance
   requirements does PII processing introduce?
{GREY}SecAI+ | CY0-001 | Episode 46{RESET}
""")
