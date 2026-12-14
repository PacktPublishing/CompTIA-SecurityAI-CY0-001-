#!/usr/bin/env python3
"""
SecAI+ CY0-001 | Episode 50 Demo
AI Roles and Responsibilities
───────────────────────────────
Simulates: AI role registry audit (are all six roles filled?),
RACI matrix for a high-risk AI deployment decision, escalation
path validation, and cross-functional coordination gap detection.
"""

import time
from dataclasses import dataclass, field
from typing import Optional

RESET  = "\033[0m";  BOLD   = "\033[1m"
TEAL   = "\033[36m"; BLUE   = "\033[34m"
GREEN  = "\033[32m"; YELLOW = "\033[33m"
RED    = "\033[31m"; GREY   = "\033[90m"

def banner(t):
    w = 68
    print(f"\n{BOLD}{TEAL}{'─'*w}\n  {t}\n{'─'*w}{RESET}")

def check(label, status, detail=""):
    icons = {"PASS":f"{GREEN}[PASS]{RESET}", "FAIL":f"{RED}[FAIL]{RESET}",
             "WARN":f"{YELLOW}[WARN]{RESET}", "INFO":f"{BLUE}[INFO]{RESET}"}
    icon = icons.get(status, icons["INFO"])
    print(f"  {icon}  {label:<46}  {GREY}{detail}{RESET}")
    time.sleep(0.04)

def section(t):
    print(f"\n{BOLD}{BLUE}▶  {t}{RESET}")

banner("SecAI+  |  Episode 50  |  AI Roles and Accountability Assessment")

# ─── 1. AI Role Registry ──────────────────────────────────────────────────
section("Module 1 — AI Role Registry Audit")

ROLE_REGISTRY = {
    "AI Product Owner":           {"filled": True,  "person": "Sarah Chen (VP Finance)", "authority": "business_decisions"},
    "AI/ML Engineer":             {"filled": True,  "person": "Mike Torres (ML Lead)",   "authority": "technical_decisions"},
    "AI Security Officer":        {"filled": True,  "person": "Alice Park (CISO team)",  "authority": "security_assessment"},
    "AI Ethics / Responsible AI": {"filled": False, "person": None,                      "authority": "ethics_review"},  # gap!
    "Data Steward":               {"filled": True,  "person": "Bob Lee (Data Gov)",      "authority": "data_classification"},
    "AI Auditor":                 {"filled": False, "person": None,                      "authority": "independent_verification"},  # gap!
    "Legal / Compliance Advisor": {"filled": True,  "person": "Carol Wu (Legal)",        "authority": "regulatory_guidance"},
}

all_results = []
for role, details in ROLE_REGISTRY.items():
    ok = details["filled"]
    all_results.append("PASS" if ok else "FAIL")
    check(f"Role: {role:<36}", "PASS" if ok else "FAIL",
          f"filled by {details['person']}" if ok else "UNFILLED — governance gap")

gaps = [r for r, d in ROLE_REGISTRY.items() if not d["filled"]]
print(f"\n  {RED if gaps else GREEN}{len(gaps)} role gap(s) identified{RESET}")
if gaps:
    for g in gaps:
        print(f"  {RED}→ {g}: no accountable party for this governance function{RESET}")

# ─── 2. RACI Matrix for High-Risk AI Deployment ───────────────────────────
section("Module 2 — RACI Matrix: High-Risk AI Deployment Decision")

# RACI: R=Responsible, A=Accountable, C=Consulted, I=Informed
RACI_MATRIX = {
    "Define business use case": {
        "AI Product Owner":    "A",
        "AI/ML Engineer":      "C",
        "AI Security Officer": "I",
        "Data Steward":        "C",
        "Legal/Compliance":    "C",
    },
    "Model selection and training": {
        "AI/ML Engineer":      "R",
        "AI Product Owner":    "A",
        "AI Security Officer": "C",
        "Data Steward":        "C",
        "Legal/Compliance":    "I",
    },
    "Security risk assessment": {
        "AI Security Officer": "R+A",
        "AI/ML Engineer":      "C",
        "AI Product Owner":    "I",
        "Data Steward":        "C",
        "Legal/Compliance":    "C",
    },
    "Data classification and governance": {
        "Data Steward":        "R+A",
        "AI/ML Engineer":      "C",
        "AI Product Owner":    "I",
        "AI Security Officer": "C",
        "Legal/Compliance":    "C",
    },
    "Production deployment approval": {
        "AI Product Owner":    "A",
        "AI/ML Engineer":      "R",
        "AI Security Officer": "C",
        "Data Steward":        "C",
        "Legal/Compliance":    "C",
    },
    "Ongoing monitoring and audit": {
        "AI Security Officer": "R",
        "AI Product Owner":    "A",
        "AI/ML Engineer":      "C",
        "Data Steward":        "C",
        "Legal/Compliance":    "I",
    },
}

roles_short = ["Product Owner","ML Engineer","Security Officer","Data Steward","Legal/Compliance"]
print(f"\n  {'Decision':<38} {'PO':>4} {'Eng':>4} {'Sec':>4} {'Data':>5} {'Legal':>6}")
print(f"  {'─'*38} {'─'*4} {'─'*4} {'─'*4} {'─'*5} {'─'*6}")

for decision, assignments in RACI_MATRIX.items():
    row = []
    for role_key in ["AI Product Owner","AI/ML Engineer","AI Security Officer","Data Steward","Legal/Compliance"]:
        cell = assignments.get(role_key, "—")
        col = TEAL if "A" in cell else (GREEN if "R" in cell else (YELLOW if "C" in cell else GREY))
        row.append(f"{col}{cell:>4}{RESET}")
    print(f"  {decision:<38} {'  '.join(row)}")
    time.sleep(0.04)

print(f"\n  {GREY}R=Responsible  A=Accountable  C=Consulted  I=Informed{RESET}")

# ─── 3. Escalation Path Validation ───────────────────────────────────────
section("Module 3 — Escalation Path Validation")

ESCALATION_PATHS = {
    "Model producing discriminatory outputs": {
        "L1": "AI/ML Engineer + Data Steward — investigate data and model",
        "L2": "AI Ethics Officer — bias assessment",
        "L3": "Governance Committee — decision on deployment",
        "L3_role_filled": False,  # Ethics role unfilled — escalation path broken!
    },
    "Security breach via AI endpoint": {
        "L1": "AI Security Officer — immediate containment",
        "L2": "CISO and Incident Response — escalation",
        "L3": "Governance Committee — post-incident review",
        "L3_role_filled": True,
    },
    "Regulatory inquiry about AI decision": {
        "L1": "Legal/Compliance Advisor — initial response",
        "L2": "AI Product Owner — business accountability",
        "L3": "Executive Leadership + Legal — regulatory engagement",
        "L3_role_filled": True,
    },
    "Model audit finding non-compliance": {
        "L1": "AI Auditor — findings documented",
        "L2": "CoE — remediation planning",
        "L3": "Governance Committee — oversight",
        "L3_role_filled": True,
        "L1_role_filled": False,  # Auditor unfilled!
    },
}

for scenario, path in ESCALATION_PATHS.items():
    l1_ok = path.get("L1_role_filled", True)
    l3_ok = path.get("L3_role_filled", True)
    path_intact = l1_ok and l3_ok
    check(f"Path: {scenario[:44]}", "PASS" if path_intact else "FAIL",
          "escalation intact" if path_intact else
          f"BROKEN — {'L1 role unfilled' if not l1_ok else 'L3 role unfilled'}")

# ─── 4. Accountability Gap Analysis ──────────────────────────────────────
section("Module 4 — Accountability Gap Scenario Analysis")

SCENARIOS = [
    {
        "scenario": "AI fraud model produced biased outcomes — nobody fixed it for 6 months",
        "root_cause": "No AI Ethics Officer to monitor fairness metrics; AI Auditor absent for independent detection",
        "missing_roles": ["AI Ethics / Responsible AI", "AI Auditor"],
    },
    {
        "scenario": "Engineering team deployed AI model without security review",
        "root_cause": "RACI did not require AI Security Officer consultation for model deployment",
        "missing_roles": [],
        "raci_gap": True,
    },
    {
        "scenario": "Regulatory inquiry could not be answered — no documentation of training data",
        "root_cause": "Data Steward role lacked clear mandate for AI training dataset documentation",
        "missing_roles": [],
        "accountability_gap": True,
    },
]

for s in SCENARIOS:
    missing = s.get("missing_roles", [])
    raci    = s.get("raci_gap", False)
    acc     = s.get("accountability_gap", False)
    print(f"\n  {RED}Scenario:{RESET} {s['scenario']}")
    print(f"  {TEAL}Root cause:{RESET} {s['root_cause']}")
    if missing:  print(f"  {RED}Missing roles:{RESET} {', '.join(missing)}")
    if raci:     print(f"  {YELLOW}RACI gap:{RESET} consultation step missing from governance matrix")
    if acc:      print(f"  {YELLOW}Accountability gap:{RESET} role exists but mandate was unclear")
    time.sleep(0.05)

# ─── Summary ──────────────────────────────────────────────────────────────
banner("Assessment Summary")
n_pass = all_results.count("PASS"); n_fail = all_results.count("FAIL")
print(f"  Role registry: {n_pass}/{len(all_results)} roles filled  ({RED}{n_fail} gap(s){RESET})")
print(f"  Broken escalation paths: {RED}2{RESET} (Ethics role + Auditor role unfilled)")
print(f"  Remediation priority: {RED}Fill AI Ethics Officer and AI Auditor immediately{RESET}")

print(f"\n{BOLD}{TEAL}Exam Key Concepts — Episode 50{RESET}")
for c, n in [
    ("Six AI roles",          "Product Owner, ML Engineer, Security Officer, Ethics Lead, Data Steward, Auditor"),
    ("Product Owner scope",   "Business outcomes accountability — shares regulatory liability from AI"),
    ("Auditor independence",  "Must be separate from CoE and operational teams — structural independence required"),
    ("RACI",                  "R=Responsible A=Accountable C=Consulted I=Informed — prevents ownership diffusion"),
    ("Escalation paths",      "'Nobody owned the problem' = RACI + escalation path gap"),
]:
    print(f"  {TEAL}•{RESET}  {BOLD}{c:<24}{RESET}  {GREY}{n}{RESET}")

print(f"""
{BOLD}{'─'*68}
Try It — Student Exercise
{'─'*68}{RESET}
1. Fill the AI Ethics Officer gap: add person = "Dr. Kim (Ethics)"
   and watch the broken escalation paths resolve.

2. Add a new RACI decision: "Fairness audit of deployed model" and
   assign the AI Ethics Officer as R+A — observe the coverage gap close.

3. Create a new scenario where a developer disabled a safety control
   without oversight — which RACI entry was missing?

4. Add AI Auditor = True with person = "External Firm" and verify
   independence is maintained (auditor ≠ any internal team).
{GREY}SecAI+ | CY0-001 | Episode 50{RESET}
""")
