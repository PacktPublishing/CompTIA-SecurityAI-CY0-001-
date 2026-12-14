#!/usr/bin/env python3
"""
SecAI+ CY0-001 | Episode 56 Demo
ISO and OECD AI Standards
──────────────────────────
Evaluates an AI management system against ISO/IEC 42001
structure, checks alignment with OECD five principles,
compares framework applicability for different organizational
needs, and produces a layered governance architecture assessment.
"""

import time

RESET  = "\033[0m";  BOLD   = "\033[1m"
TEAL   = "\033[36m"; BLUE   = "\033[34m"
GREEN  = "\033[32m"; YELLOW = "\033[33m"
RED    = "\033[31m"; GREY   = "\033[90m"

def banner(t):
    print(f"\n{BOLD}{TEAL}{'─'*66}\n  {t}\n{'─'*66}{RESET}")

def check(label, status, detail=""):
    icons = {"PASS":f"{GREEN}[PASS]{RESET}", "FAIL":f"{RED}[FAIL]{RESET}",
             "WARN":f"{YELLOW}[WARN]{RESET}"}
    icon = icons.get(status, f"{BLUE}[INFO]{RESET}")
    print(f"  {icon}  {label:<44}  {GREY}{detail}{RESET}")
    time.sleep(0.04)

def section(t):
    print(f"\n{BOLD}{BLUE}▶  {t}{RESET}")

banner("SecAI+  |  Episode 56  |  ISO/IEC 42001 and OECD Standards")

all_results = []

def record(label, status, detail=""):
    all_results.append(status)
    check(label, status, detail)

# ─── 1. ISO/IEC 42001 Readiness Assessment ────────────────────────────────
section("ISO/IEC 42001 Readiness Assessment")
print(f"  {GREY}ISO/IEC 42001 follows the same High-Level Structure as ISO 9001 and ISO 27001{RESET}\n")

ISO_42001_REQUIREMENTS = {
    "4 — Organizational Context": {
        "Understanding org and its context": True,
        "Understanding needs of interested parties": True,
        "Determining scope of AI management system": True,
        "AI management system and its processes": False,  # not fully documented
    },
    "5 — Leadership": {
        "Leadership and commitment": True,
        "AI policy": True,
        "Organizational roles and responsibilities": True,
    },
    "6 — Planning": {
        "Actions to address risks and opportunities": True,
        "AI objectives and planning to achieve them": False,  # no measurable AI objectives
        "Planning of changes": True,
    },
    "7 — Support": {
        "Resources for AI management": True,
        "Competence of AI personnel": True,
        "Awareness of AI policy": True,
        "Communication about AI governance": False,  # internal comms gap
        "Documented information": True,
    },
    "8 — Operation": {
        "Operational planning and control": True,
        "Responsible AI system development": True,
        "AI system risk assessment": True,
        "AI system risk treatment": True,
    },
    "9 — Performance Evaluation": {
        "Monitoring, measurement, analysis": True,
        "Internal audit": False,  # no AI-specific internal audit
        "Management review": True,
    },
    "10 — Improvement": {
        "Nonconformity and corrective action": True,
        "Continual improvement": False,  # no structured improvement process
    },
}

clause_scores = {}
for clause, requirements in ISO_42001_REQUIREMENTS.items():
    passed = sum(1 for v in requirements.values() if v)
    total = len(requirements)
    clause_scores[clause] = passed / total * 100
    print(f"  {BOLD}{clause}{RESET}  ({passed}/{total})")
    for req, ok in requirements.items():
        record(f"  {req[:44]}", "PASS" if ok else "FAIL",
               "" if ok else "gap")

overall = sum(clause_scores.values()) / len(clause_scores)
print(f"\n  Overall ISO/IEC 42001 readiness: {GREEN if overall>=80 else YELLOW}{overall:.0f}%{RESET}")
print(f"  {YELLOW}Certification assessment: NOT READY — 5 gaps require remediation{RESET}")

# ─── 2. OECD AI Principles Alignment ─────────────────────────────────────
section("OECD AI Principles Alignment Check")

OECD_PRINCIPLES = {
    "Principle 1: Inclusive growth, sustainable development, well-being": {
        "documented": True,
        "evidence": "AI impact assessment includes societal benefit analysis",
    },
    "Principle 2: Human-centred values and fairness": {
        "documented": True,
        "evidence": "Fairness auditing and bias controls in place (Ep 51)",
    },
    "Principle 3: Transparency and explainability": {
        "documented": True,
        "evidence": "SHAP explainability implemented, users informed of AI involvement",
    },
    "Principle 4: Robustness, security, and safety": {
        "documented": False,
        "evidence": "Security assessment incomplete — adversarial testing not done",
    },
    "Principle 5: Accountability": {
        "documented": True,
        "evidence": "RACI defined, AI Auditor role filled, escalation paths documented",
    },
}

for principle, details in OECD_PRINCIPLES.items():
    ok = details["documented"]
    record(principle[:50], "PASS" if ok else "FAIL", details["evidence"][:50])

# ─── 3. Framework Selection Decision Matrix ───────────────────────────────
section("Framework Selection Decision Matrix")

SCENARIOS = [
    {
        "scenario": "EU customer wants third-party certification proof of AI governance",
        "best_framework": "ISO/IEC 42001",
        "reason": "Certifiable — third-party audit provides verifiable proof",
        "alternatives": ["NIST AI RMF — no certification path; cannot satisfy external certification req"],
    },
    {
        "scenario": "US federal contractor needs structured AI risk management guidance",
        "best_framework": "NIST AI RMF",
        "reason": "US government origin, voluntary, widely adopted in federal context",
        "alternatives": ["ISO/IEC 42001 — could complement but not primary for US federal context"],
    },
    {
        "scenario": "Board needs ethical foundation principles for AI strategy",
        "best_framework": "OECD AI Principles",
        "reason": "Values-based, intergovernmental, provides high-level ethical foundation",
        "alternatives": ["EU AI Act — compliance focus, not foundational ethics framework"],
    },
    {
        "scenario": "Organization must comply with EU mandatory AI requirements",
        "best_framework": "EU AI Act",
        "reason": "Mandatory regulation — legal compliance cannot be satisfied by voluntary frameworks",
        "alternatives": ["NIST/ISO — voluntary, cannot substitute for mandatory regulatory compliance"],
    },
]

for s in SCENARIOS:
    print(f"\n  {BOLD}Scenario:{RESET} {s['scenario']}")
    print(f"  {TEAL}Best framework: {s['best_framework']}{RESET}")
    print(f"  {GREY}Reason: {s['reason']}{RESET}")
    for alt in s["alternatives"]:
        print(f"  {YELLOW}Alternative:{RESET} {GREY}{alt}{RESET}")
    time.sleep(0.04)

# ─── 4. Layered Governance Architecture ──────────────────────────────────
section("Layered Governance Architecture Assessment")

GOVERNANCE_LAYERS = {
    "EU AI Act (Legal requirements)":   {"in_place": True,  "contribution": "Mandatory minimum compliance — risk tiers, prohibited uses, penalties"},
    "NIST AI RMF (Operational process)":{"in_place": True,  "contribution": "Govern/Map/Measure/Manage lifecycle — operational risk management"},
    "ISO/IEC 42001 (Certifiable AIMS)": {"in_place": False, "contribution": "Management system structure — demonstrates governance to external parties"},
    "OECD AI Principles (Ethics foundation)":{"in_place": True, "contribution": "Values-based ethical alignment — informs all governance decisions"},
}

for layer, details in GOVERNANCE_LAYERS.items():
    ok = details["in_place"]
    check(f"{layer[:46]}", "PASS" if ok else "FAIL", details["contribution"][:55])

print(f"""
{BOLD}{'─'*66}
Try It — Student Exercise
{'─'*66}{RESET}
1. Fix the ISO/IEC 42001 gaps: set internal audit=True and
   continual improvement=True — recalculate readiness score.

2. Fix OECD Principle 4 (Robustness): complete adversarial testing —
   set documented=True and observe full alignment achieved.

3. Add ISO/IEC 42001 to GOVERNANCE_LAYERS (in_place=True) and observe
   layered governance architecture becomes complete.

4. Create a new scenario: "Startup wants AI governance with no budget
   for certification" — which framework is most appropriate and why?
{GREY}SecAI+ | CY0-001 | Episode 56{RESET}
""")
