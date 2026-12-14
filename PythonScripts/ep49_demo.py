#!/usr/bin/env python3
"""
SecAI+ CY0-001 | Episode 49 Demo
AI Governance Structures
─────────────────────────
Simulates: Center of Excellence function audit, governance committee
review workflow, policy framework completeness check, AI use case
risk-based authorization, and governance maturity assessment.
"""

import time
from datetime import datetime

RESET  = "\033[0m";  BOLD   = "\033[1m"
TEAL   = "\033[36m"; BLUE   = "\033[34m"
GREEN  = "\033[32m"; YELLOW = "\033[33m"
RED    = "\033[31m"; GREY   = "\033[90m"

def banner(t):
    print(f"\n{BOLD}{TEAL}{'─'*68}\n  {t}\n{'─'*68}{RESET}")

def check(label, status, detail=""):
    icons = {"PASS":f"{GREEN}[PASS]{RESET}", "FAIL":f"{RED}[FAIL]{RESET}",
             "WARN":f"{YELLOW}[WARN]{RESET}", "INFO":f"{BLUE}[INFO]{RESET}"}
    icon = icons.get(status, icons["INFO"])
    print(f"  {icon}  {label:<44}  {GREY}{detail}{RESET}")
    time.sleep(0.04)

def section(t):
    print(f"\n{BOLD}{BLUE}▶  {t}{RESET}")

banner("SecAI+  |  Episode 49  |  AI Governance Structures Assessment")

# ─── 1. Center of Excellence Function Audit ───────────────────────────────
section("Module 1 — Center of Excellence Function Audit")

COE_STATE = {
    # Standards setting
    "ai_use_standards_documented":        True,
    "data_handling_requirements_defined": True,
    "testing_validation_requirements":    True,
    "monitoring_requirements_defined":    False,  # gap!
    # Technical enablement
    "implementation_guidance_published":  True,
    "reusable_framework_components":      True,
    "compliance_made_easy":               False,  # gap — teams find it hard
    # Risk evaluation
    "pre_deployment_risk_assessment":     True,
    "risk_framework_documented":          True,
    "coe_approval_required":              True,
}

COE_FUNCTIONS = {
    "Standards Setting": ["ai_use_standards_documented","data_handling_requirements_defined",
                          "testing_validation_requirements","monitoring_requirements_defined"],
    "Technical Enablement": ["implementation_guidance_published","reusable_framework_components",
                              "compliance_made_easy"],
    "Risk Evaluation": ["pre_deployment_risk_assessment","risk_framework_documented","coe_approval_required"],
}

all_results = []
for function, checks in COE_FUNCTIONS.items():
    print(f"\n  {BOLD}{TEAL}CoE Function: {function}{RESET}")
    for c in checks:
        ok = COE_STATE[c]
        status = "PASS" if ok else "FAIL"
        all_results.append(status)
        check(c.replace("_", " ").title()[:48], status,
              "in place" if ok else "GAP — CoE function incomplete")

coe_score = all_results.count("PASS") / len(all_results) * 100
print(f"\n  CoE completeness: {GREEN if coe_score>=80 else YELLOW}{coe_score:.0f}%{RESET}")

# ─── 2. Governance Committee: Use Case Authorization Workflow ─────────────
section("Module 2 — Governance Committee: Use Case Risk Authorization")

AI_USE_CASES = [
    {
        "name": "SOC Alert Triage Assistant",
        "data_sensitivity": "internal",
        "automation_level": "advisory_only",
        "regulatory_scope": False,
        "decision_impact":  "low",
        "approved_by":      "CoE",
    },
    {
        "name": "Customer Credit Scoring AI",
        "data_sensitivity": "restricted",
        "automation_level": "automated_decision",
        "regulatory_scope": True,   # FCRA/ECOA
        "decision_impact":  "high",
        "approved_by":      None,   # escalation required!
    },
    {
        "name": "HR Candidate Screening AI",
        "data_sensitivity": "confidential",
        "automation_level": "automated_decision",
        "regulatory_scope": True,   # EEOC
        "decision_impact":  "high",
        "approved_by":      None,
    },
    {
        "name": "Threat Intel Summarization",
        "data_sensitivity": "confidential",
        "automation_level": "advisory_only",
        "regulatory_scope": False,
        "decision_impact":  "low",
        "approved_by":      "CoE",
    },
    {
        "name": "Autonomous Endpoint Isolation",
        "data_sensitivity": "internal",
        "automation_level": "automated_action",
        "regulatory_scope": False,
        "decision_impact":  "high",
        "approved_by":      None,   # committee required for autonomous high-impact
    },
]

def required_approver(use_case: dict) -> str:
    if use_case["regulatory_scope"] or use_case["decision_impact"] == "high":
        return "Governance Committee"
    if use_case["data_sensitivity"] in ("confidential","restricted"):
        return "CoE"
    return "Business Unit"

for uc in AI_USE_CASES:
    required = required_approver(uc)
    actual   = uc["approved_by"] or "PENDING"
    approved = uc["approved_by"] is not None
    escalated = required == "Governance Committee"
    status   = "PASS" if approved else ("WARN" if escalated else "FAIL")
    check(f"{uc['name'][:44]}",
          status,
          f"required={required}  actual={actual}  "
          f"{'→ ESCALATION NEEDED' if not approved else ''}")

# ─── 3. Policy Framework Completeness ────────────────────────────────────
section("Module 3 — AI Governance Policy Framework Completeness")

POLICY_FRAMEWORK = {
    "Acceptable Use Policy": {
        "documented": True,
        "components": {
            "permitted_applications": True,
            "permitted_data_types":   True,
            "approved_tool_registry": True,
        }
    },
    "Prohibited Uses Policy": {
        "documented": True,
        "components": {
            "prohibited_use_cases_listed":   True,
            "enforcement_mechanism_defined": False,  # gap!
        }
    },
    "Data Governance Policy": {
        "documented": True,
        "components": {
            "classification_requirements": True,
            "handling_standards":          True,
            "privacy_protections":         True,
            "retention_limits":            False,  # gap!
        }
    },
    "Third-Party AI Policy": {
        "documented": False,   # policy not yet created!
        "components": {}
    },
}

policy_results = []
for policy_name, policy in POLICY_FRAMEWORK.items():
    if not policy["documented"]:
        check(f"Policy: {policy_name}", "FAIL", "POLICY NOT DOCUMENTED — critical governance gap")
        policy_results.append("FAIL")
        continue
    for component, present in policy["components"].items():
        status = "PASS" if present else "FAIL"
        policy_results.append(status)
        check(f"  {component.replace('_',' ').title()[:42]}", status,
              f"{policy_name}" if not present else "")

policy_score = policy_results.count("PASS") / max(len(policy_results),1) * 100
print(f"\n  Policy completeness: {GREEN if policy_score>=80 else RED}{policy_score:.0f}%{RESET}")
print(f"  {RED}Third-Party AI Policy not documented — significant governance gap{RESET}")

# ─── 4. Governance Maturity Assessment ───────────────────────────────────
section("Module 4 — Governance Maturity Assessment")

MATURITY_INDICATORS = {
    "Structured policies exist":              True,
    "CoE established and active":             True,
    "Committee oversight in place":           True,
    "Consistent cross-BU application":        False,  # inconsistent
    "Governance metrics tracked":             False,  # not yet
    "Policy effectiveness measured":          False,  # not yet
    "Continuous improvement process active":  False,  # not yet
    "Proactive regulatory monitoring":        True,
}

true_count = sum(1 for v in MATURITY_INDICATORS.values() if v)
total_ind  = len(MATURITY_INDICATORS)

MATURITY_LEVELS = {
    1: ("Ad hoc",     0.0,  0.25),
    2: ("Developing", 0.25, 0.50),
    3: ("Defined",    0.50, 0.70),
    4: ("Managed",    0.70, 0.88),
    5: ("Optimizing", 0.88, 1.01),
}

score = true_count / total_ind
maturity_level = next(lvl for lvl, (name, lo, hi) in MATURITY_LEVELS.items() if lo <= score < hi)
maturity_name  = MATURITY_LEVELS[maturity_level][0]

for indicator, present in MATURITY_INDICATORS.items():
    check(indicator, "PASS" if present else "WARN",
          "present" if present else "absent — limits maturity advancement")

col = GREEN if maturity_level >= 3 else YELLOW
print(f"\n  {BOLD}Governance Maturity: {col}Level {maturity_level} — {maturity_name}{RESET}  "
      f"({true_count}/{total_ind} indicators present)")
print(f"  Next step: establish governance metrics tracking to advance to Level 4 (Managed)")

# ─── Summary ───────────────────────────────────────────────────────────────
banner("Governance Assessment Summary")
n_pass = all_results.count("PASS") + policy_results.count("PASS")
n_fail = all_results.count("FAIL") + policy_results.count("FAIL")
print(f"  CoE completeness:    {GREEN if coe_score>=80 else YELLOW}{coe_score:.0f}%{RESET}")
print(f"  Policy completeness: {GREEN if policy_score>=80 else RED}{policy_score:.0f}%{RESET}")
print(f"  Maturity level:      {col}Level {maturity_level} — {maturity_name}{RESET}")
print(f"  Critical gaps: {RED}Third-Party AI Policy missing, 3 committee escalations pending{RESET}")

print(f"\n{BOLD}{TEAL}Exam Key Concepts — Episode 49{RESET}")
for c, n in [
    ("CoE three functions",   "Standards setting, technical enablement, risk evaluation"),
    ("Committee vs CoE",      "Committee = decision authority; CoE = advises and implements"),
    ("Policy four components","Acceptable use + prohibited + data governance + third-party AI"),
    ("Escalation thresholds", "Regulatory scope or high decision impact → committee required"),
    ("Five maturity levels",  "Ad hoc(1) → Developing(2) → Defined(3) → Managed(4) → Optimizing(5)"),
]:
    print(f"  {TEAL}•{RESET}  {BOLD}{c:<28}{RESET}  {GREY}{n}{RESET}")

print(f"""
{BOLD}{'─'*68}
Try It — Student Exercise
{'─'*68}{RESET}
1. Add "monitoring_requirements_defined": True and "compliance_made_easy": True
   — watch CoE completeness rise and recalculate maturity.

2. Approve "Customer Credit Scoring AI" at Governance Committee level —
   set approved_by = "Governance Committee" and verify check passes.

3. Create the Third-Party AI Policy with all four required components:
   vendor_vetting_criteria, contractual_requirements,
   data_residency_requirements, ongoing_monitoring.

4. Add governance metrics tracking indicators (True) and observe the
   maturity level advance from Defined (3) to Managed (4).
{GREY}SecAI+ | CY0-001 | Episode 49{RESET}
""")
