#!/usr/bin/env python3
"""
SecAI+ CY0-001 | Episode 55 Demo
NIST AI Risk Management Framework
────────────────────────────────────
Simulates the four NIST AI RMF core functions (Govern, Map,
Measure, Manage) applied to a real AI deployment decision,
evaluating completeness of each function and identifying gaps
in the continuous risk management lifecycle.
"""

import time
from dataclasses import dataclass, field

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

def section(t, fn_color=TEAL):
    print(f"\n{BOLD}{fn_color}▶  {t}{RESET}")

banner("SecAI+  |  Episode 55  |  NIST AI RMF Lifecycle Assessment")

# ─── AI System Under Assessment ──────────────────────────────────────────
AI_SYSTEM = {
    "name": "InsureTriage AI — Claims Priority Classifier",
    "purpose": "Automated prioritization of insurance claims for adjuster review",
    "data": "Claims data including PII, medical records, financial information",
    "automation_level": "automated_recommendation",
    "regulatory_scope": ["HIPAA", "State insurance regulations"],
    "deployment_stage": "pre-production",
}
print(f"  System: {BOLD}{AI_SYSTEM['name']}{RESET}")
print(f"  Purpose: {AI_SYSTEM['purpose']}")
print(f"  Data: {AI_SYSTEM['data']}")
print(f"  Regulatory scope: {', '.join(AI_SYSTEM['regulatory_scope'])}\n")

all_results = []

def record(label, status, detail=""):
    all_results.append(status)
    check(label, status, detail)

# ─── GOVERN Function ──────────────────────────────────────────────────────
section("FUNCTION 1 — GOVERN: Organizational Context and Authority", GREEN)

GOVERN_STATE = {
    "AI risk management policy documented":         True,
    "AI risk tolerance defined for this use case":  True,
    "Roles and responsibilities assigned (RACI)":   True,
    "Senior leadership awareness and sign-off":      True,
    "AI governance integrated into enterprise RM":  False,  # gap — siloed
    "Escalation procedures documented":             True,
    "AI acceptable use policy communicated":        True,
}
for label, ok in GOVERN_STATE.items():
    record(label[:50], "PASS" if ok else "FAIL",
           "in place" if ok else "GAP — AI governance operates in silo")

govern_score = sum(1 for v in GOVERN_STATE.values() if v) / len(GOVERN_STATE) * 100
print(f"\n  GOVERN completeness: {GREEN if govern_score>=85 else YELLOW}{govern_score:.0f}%{RESET}")

# ─── MAP Function ─────────────────────────────────────────────────────────
section("FUNCTION 2 — MAP: Context and Risk Identification", BLUE)

MAP_STATE = {
    "AI system categorized by use and risk level":    True,
    "Stakeholders identified (claimants, adjusters)": True,
    "Applicable regulations documented (HIPAA)":      True,
    "Potential harms to individuals documented":       False,  # gap!
    "Potential harms to organization documented":      True,
    "Data inputs and provenance documented":           True,
    "System limitations and failure modes identified": False,  # gap!
    "Third-party components cataloged":                True,
}
for label, ok in MAP_STATE.items():
    record(label[:50], "PASS" if ok else "FAIL",
           "documented" if ok else "GAP — MAP function incomplete")

map_score = sum(1 for v in MAP_STATE.values() if v) / len(MAP_STATE) * 100
print(f"\n  MAP completeness: {GREEN if map_score>=85 else YELLOW}{map_score:.0f}%{RESET}")

# ─── MEASURE Function ─────────────────────────────────────────────────────
section("FUNCTION 3 — MEASURE: Risk Analysis and Quantification", YELLOW)

MEASURE_STATE = {
    "Bias/fairness assessment completed":             True,
    "Accuracy and performance benchmarking done":     True,
    "Adversarial testing (injection/extraction)":     False,  # not done!
    "Privacy risk assessment (inference attacks)":    False,  # not done!
    "Existing control effectiveness evaluated":       True,
    "Risk severity and likelihood quantified":        True,
    "Model explainability validated (SHAP/LIME)":     True,
    "Regulatory compliance evidence gathered":        False,  # gap — HIPAA not validated
}
for label, ok in MEASURE_STATE.items():
    record(label[:50], "PASS" if ok else "FAIL",
           "completed" if ok else "GAP — MEASURE function incomplete")

measure_score = sum(1 for v in MEASURE_STATE.values() if v) / len(MEASURE_STATE) * 100
print(f"\n  MEASURE completeness: {GREEN if measure_score>=85 else YELLOW}{measure_score:.0f}%{RESET}")

# ─── MANAGE Function ──────────────────────────────────────────────────────
section("FUNCTION 4 — MANAGE: Response Implementation and Monitoring", RED)

MANAGE_STATE = {
    "Risk response plan aligned to risk tolerance":   True,
    "Technical controls implemented (Domain 2)":      True,
    "Resources allocated proportional to risk":       True,
    "AI incident response capability established":    False,  # gap!
    "Production monitoring configured":               True,
    "Periodic risk review schedule defined":          False,  # static — no review cycle
    "Feedback loop to Map function established":      False,  # gap — no cycle!
    "Residual risk formally accepted and documented": True,
}
for label, ok in MANAGE_STATE.items():
    record(label[:50], "PASS" if ok else "FAIL",
           "in place" if ok else "GAP — MANAGE function incomplete")

manage_score = sum(1 for v in MANAGE_STATE.values() if v) / len(MANAGE_STATE) * 100
print(f"\n  MANAGE completeness: {GREEN if manage_score>=85 else YELLOW}{manage_score:.0f}%{RESET}")

# ─── Lifecycle Continuity Check ───────────────────────────────────────────
section("RMF Lifecycle Continuity Assessment", TEAL)

LIFECYCLE_CHECKS = {
    "Govern → Map: governance authority enables risk identification":    govern_score >= 85,
    "Map → Measure: identified risks have measurement activities":       map_score >= 85,
    "Measure → Manage: quantified risks have response plans":            measure_score >= 85,
    "Manage → Map: monitoring feeds back to risk identification":        MANAGE_STATE.get("Feedback loop to Map function established", False),
    "Continuous cycle (not one-time assessment)":                        MANAGE_STATE.get("Periodic risk review schedule defined", False),
}

for label, ok in LIFECYCLE_CHECKS.items():
    check(label[:52], "PASS" if ok else "FAIL",
          "lifecycle intact" if ok else "CYCLE BROKEN — RMF not functioning as continuous process")

# ─── Summary ──────────────────────────────────────────────────────────────
banner("NIST AI RMF Assessment Summary")
print(f"  GOVERN:  {GREEN if govern_score>=85 else YELLOW}{govern_score:.0f}%{RESET}")
print(f"  MAP:     {GREEN if map_score>=85 else YELLOW}{map_score:.0f}%{RESET}")
print(f"  MEASURE: {GREEN if measure_score>=85 else YELLOW}{measure_score:.0f}%{RESET}")
print(f"  MANAGE:  {GREEN if manage_score>=85 else YELLOW}{manage_score:.0f}%{RESET}")

critical_gaps = [
    "Potential individual harms not documented (MAP)",
    "Adversarial testing not completed (MEASURE)",
    "HIPAA compliance evidence not gathered (MEASURE)",
    "AI incident response not established (MANAGE)",
    "Feedback loop from Manage to Map not implemented (CYCLE BROKEN)",
]
print(f"\n  {RED}Critical gaps ({len(critical_gaps)}):{RESET}")
for g in critical_gaps:
    print(f"    {RED}→{RESET} {g}")
print(f"\n  {RED}Deployment recommendation: DO NOT DEPLOY until MEASURE gaps resolved and RMF cycle established{RESET}")

print(f"\n{BOLD}{TEAL}Exam Key Concepts — Episode 55{RESET}")
for c, n in [
    ("Govern = foundational", "Provides authority and context for all other functions"),
    ("Map before Measure",    "Cannot quantify risks not yet identified"),
    ("Manage → Map cycle",   "Continuous loop — one-time assessment = broken RMF"),
    ("NIST = voluntary",      "Unlike mandatory EU AI Act — know the distinction"),
    ("4 functions not phases","Interconnected continuous activities throughout lifecycle"),
]:
    print(f"  {TEAL}•{RESET}  {BOLD}{c:<26}{RESET}  {GREY}{n}{RESET}")

print(f"""
{BOLD}{'─'*68}
Try It — Student Exercise
{'─'*68}{RESET}
1. Fix the MAP gaps: set individual harms and failure modes to True.
   Does the Manage→Map feedback cycle status improve automatically?

2. Add adversarial testing (MEASURE) and observe MEASURE score rise.
   At what threshold does the deployment recommendation change?

3. Implement the feedback loop: set the Map→Manage flag to True.
   Which lifecycle continuity check resolves?

4. Create a second AI system (e.g., "ClaimsChat AI — Customer Bot")
   and run the same RMF assessment — compare risk profiles.
{GREY}SecAI+ | CY0-001 | Episode 55{RESET}
""")
