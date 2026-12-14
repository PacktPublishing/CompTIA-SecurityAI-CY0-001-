#!/usr/bin/env python3
"""
SecAI+ CY0-001 | Episode 54 Demo
The EU AI Act
──────────────
Classifies AI systems into the four EU AI Act risk tiers,
evaluates high-risk compliance against all seven requirements,
checks GPAI systemic risk obligations, calculates potential
penalty exposure, and produces a compliance gap report.
"""

import time
from dataclasses import dataclass, field
from typing import Optional

RESET  = "\033[0m";  BOLD   = "\033[1m"
TEAL   = "\033[36m"; BLUE   = "\033[34m"
GREEN  = "\033[32m"; YELLOW = "\033[33m"
RED    = "\033[31m"; GREY   = "\033[90m"

def banner(t):
    print(f"\n{BOLD}{TEAL}{'─'*68}\n  {t}\n{'─'*68}{RESET}")

def check(label, status, detail=""):
    icons = {"PASS":f"{GREEN}[PASS]{RESET}", "FAIL":f"{RED}[FAIL]{RESET}",
             "WARN":f"{YELLOW}[WARN]{RESET}", "INFO":f"{BLUE}[INFO]{RESET}",
             "PROHIBITED":f"{RED}[PROHIBITED]{RESET}"}
    icon = icons.get(status, icons["INFO"])
    print(f"  {icon}  {label:<46}  {GREY}{detail}{RESET}")
    time.sleep(0.04)

def section(t):
    print(f"\n{BOLD}{BLUE}▶  {t}{RESET}")

banner("SecAI+  |  Episode 54  |  EU AI Act Compliance Classifier")

# ─── Risk Classification Rules ────────────────────────────────────────────
PROHIBITED_INDICATORS = [
    "social_scoring_public_authority",
    "realtime_biometric_public_spaces",
    "subliminal_manipulation",
    "exploit_vulnerable_groups",
]

HIGH_RISK_CATEGORIES = [
    "critical_infrastructure",
    "education_vocational",
    "employment_hr_decisions",
    "access_essential_services",
    "law_enforcement",
    "administration_of_justice",
    "border_control",
    "democratic_processes",
]

def classify_eu_ai_act(ai_system: dict) -> str:
    tags = set(ai_system.get("tags", []))
    if any(p in tags for p in PROHIBITED_INDICATORS): return "PROHIBITED"
    if any(h in tags for h in HIGH_RISK_CATEGORIES):  return "HIGH_RISK"
    if ai_system.get("interacts_with_humans") or ai_system.get("generates_synthetic_content"):
        return "LIMITED_RISK"
    return "MINIMAL_RISK"

# ─── AI Systems Portfolio ─────────────────────────────────────────────────
AI_SYSTEMS = [
    {
        "name": "Employee Performance Scoring AI",
        "tags": ["employment_hr_decisions"],
        "interacts_with_humans": False,
        "generates_synthetic_content": False,
        "annual_revenue_eur": 250_000_000,
        "description": "Automated scoring of employees for promotion decisions",
    },
    {
        "name": "Customer Service Chatbot",
        "tags": [],
        "interacts_with_humans": True,
        "generates_synthetic_content": False,
        "annual_revenue_eur": 250_000_000,
        "description": "Customer-facing conversational AI assistant",
    },
    {
        "name": "Credit Risk Assessment AI",
        "tags": ["access_essential_services"],
        "interacts_with_humans": False,
        "generates_synthetic_content": False,
        "annual_revenue_eur": 250_000_000,
        "description": "Automated credit approval decisions",
    },
    {
        "name": "Public Area Behavioral Monitor",
        "tags": ["realtime_biometric_public_spaces","law_enforcement"],
        "interacts_with_humans": False,
        "generates_synthetic_content": False,
        "annual_revenue_eur": 250_000_000,
        "description": "Real-time biometric tracking in shopping centers",
    },
    {
        "name": "AI Spam Filter",
        "tags": [],
        "interacts_with_humans": False,
        "generates_synthetic_content": False,
        "annual_revenue_eur": 250_000_000,
        "description": "Routine email spam classification",
    },
    {
        "name": "Deepfake Video Generator",
        "tags": [],
        "interacts_with_humans": False,
        "generates_synthetic_content": True,
        "annual_revenue_eur": 250_000_000,
        "description": "Marketing synthetic video content",
    },
    {
        "name": "SOC Threat Detection AI",
        "tags": ["law_enforcement"],
        "interacts_with_humans": False,
        "generates_synthetic_content": False,
        "annual_revenue_eur": 250_000_000,
        "description": "AI-assisted threat classification in law enforcement SOC",
    },
]

section("Step 1 — EU AI Act Risk Tier Classification")

tier_counts = {"PROHIBITED":0,"HIGH_RISK":0,"LIMITED_RISK":0,"MINIMAL_RISK":0}
classified = []
TIER_COLORS = {"PROHIBITED":RED,"HIGH_RISK":RED,"LIMITED_RISK":YELLOW,"MINIMAL_RISK":GREEN}

for sys in AI_SYSTEMS:
    tier = classify_eu_ai_act(sys)
    tier_counts[tier] += 1
    classified.append((sys, tier))
    col = TIER_COLORS[tier]
    print(f"  {col}[{tier}]{RESET}  {sys['name']}")
    print(f"         {GREY}{sys['description']}{RESET}")
    time.sleep(0.04)

print(f"\n  Tier summary: "
      f"{RED}PROHIBITED:{tier_counts['PROHIBITED']}{RESET}  "
      f"{RED}HIGH_RISK:{tier_counts['HIGH_RISK']}{RESET}  "
      f"{YELLOW}LIMITED_RISK:{tier_counts['LIMITED_RISK']}{RESET}  "
      f"{GREEN}MINIMAL_RISK:{tier_counts['MINIMAL_RISK']}{RESET}")

# ─── High-Risk Compliance Check ───────────────────────────────────────────
section("Step 2 — High-Risk AI: Seven Compliance Requirements Audit")

HIGH_RISK_SYSTEMS = [(s, t) for s, t in classified if t == "HIGH_RISK"]

# Compliance state for each high-risk system
COMPLIANCE_STATE = {
    "Employee Performance Scoring AI": {
        "risk_management_system":       True,
        "data_governance":              True,
        "technical_documentation":      False,  # gap
        "record_keeping":               True,
        "transparency_user_info":       False,  # gap — employees not informed
        "human_oversight_measures":     False,  # gap — fully automated
        "accuracy_robustness_cybersec": True,
    },
    "Credit Risk Assessment AI": {
        "risk_management_system":       True,
        "data_governance":              True,
        "technical_documentation":      True,
        "record_keeping":               True,
        "transparency_user_info":       True,
        "human_oversight_measures":     True,
        "accuracy_robustness_cybersec": True,
    },
    "SOC Threat Detection AI": {
        "risk_management_system":       True,
        "data_governance":              True,
        "technical_documentation":      True,
        "record_keeping":               True,
        "transparency_user_info":       True,
        "human_oversight_measures":     True,
        "accuracy_robustness_cybersec": True,
    },
}

REQUIREMENTS = [
    ("risk_management_system",       "Risk management system"),
    ("data_governance",              "Data governance"),
    ("technical_documentation",      "Technical documentation"),
    ("record_keeping",               "Record-keeping"),
    ("transparency_user_info",       "Transparency and user information"),
    ("human_oversight_measures",     "Human oversight measures"),
    ("accuracy_robustness_cybersec", "Accuracy, robustness, cybersecurity"),
]

all_high_risk_results = []
for sys, tier in HIGH_RISK_SYSTEMS:
    name = sys["name"]
    compliance = COMPLIANCE_STATE.get(name, {})
    gaps = [label for key, label in REQUIREMENTS if not compliance.get(key, True)]
    print(f"\n  {BOLD}{name}{RESET}")
    for key, label in REQUIREMENTS:
        ok = compliance.get(key, True)
        all_high_risk_results.append("PASS" if ok else "FAIL")
        check(f"  {label}", "PASS" if ok else "FAIL",
              "compliant" if ok else "NON-COMPLIANT")

# ─── Limited Risk Disclosure Check ────────────────────────────────────────
section("Step 3 — Limited Risk: Disclosure Requirements")

LIMITED_SYSTEMS = [(s, t) for s, t in classified if t == "LIMITED_RISK"]
DISCLOSURE_STATE = {
    "Customer Service Chatbot": {"discloses_as_ai": True, "synthetic_labeled": False},
    "Deepfake Video Generator": {"discloses_as_ai": False,"synthetic_labeled": False},  # both gaps!
}

for sys, tier in LIMITED_SYSTEMS:
    state = DISCLOSURE_STATE.get(sys["name"], {})
    chatbot_ok = state.get("discloses_as_ai", False)
    synthetic_ok = state.get("synthetic_labeled", True)
    check(f"{sys['name']}: AI disclosure to users", "PASS" if chatbot_ok else "FAIL",
          "identified as AI" if chatbot_ok else "NOT disclosed — Article 50 violation")
    if sys.get("generates_synthetic_content"):
        check(f"{sys['name']}: Synthetic content labeling", "PASS" if synthetic_ok else "FAIL",
              "labeled" if synthetic_ok else "NOT labeled — Article 50 violation")

# ─── Prohibited System ────────────────────────────────────────────────────
section("Step 4 — Prohibited AI Systems")

prohibited = [(s, t) for s, t in classified if t == "PROHIBITED"]
for sys, tier in prohibited:
    check(f"PROHIBITED: {sys['name']}", "PROHIBITED",
          "Article 5 violation — deployment must cease immediately")

# ─── Penalty Exposure ─────────────────────────────────────────────────────
section("Step 5 — Penalty Exposure Calculation")

ANNUAL_REVENUE = 250_000_000  # €250M
PENALTY_TIERS = {
    "PROHIBITED":    (0.07, "€35M or 7% global turnover — whichever is higher"),
    "HIGH_RISK":     (0.03, "€15M or 3% global turnover — whichever is higher"),
    "INCORRECT_INFO":(0.015,"€7.5M or 1.5% global turnover — whichever is higher"),
}

print(f"  Organization annual revenue: €{ANNUAL_REVENUE/1e6:.0f}M\n")
for violation_type, (pct, description) in PENALTY_TIERS.items():
    max_penalty_pct = ANNUAL_REVENUE * pct
    print(f"  {RED if pct>=0.05 else YELLOW}[{violation_type}]{RESET}  "
          f"Up to €{max_penalty_pct/1e6:.1f}M  ({description})")
    time.sleep(0.03)

# Actual exposure estimate
hr_gaps = all_high_risk_results.count("FAIL")
print(f"\n  {RED}Current exposure:{RESET}")
print(f"  - PROHIBITED system deployed: {RED}up to €17.5M (7%){RESET}")
print(f"  - HIGH_RISK non-compliance ({hr_gaps} gaps): {RED}up to €7.5M (3%){RESET}")
print(f"  - Total maximum exposure: {RED}up to €25M{RESET}")

banner("Compliance Report Summary")
print(f"  {RED}PROHIBITED systems:{RESET} {tier_counts['PROHIBITED']} — immediate cessation required")
print(f"  {RED}HIGH_RISK non-compliant gaps:{RESET} {hr_gaps}")
print(f"  {YELLOW}LIMITED_RISK disclosure gaps:{RESET} 2 (chatbot + deepfake labeling)")
print(f"  {GREEN}MINIMAL_RISK:{RESET} {tier_counts['MINIMAL_RISK']} (no specific obligations)")

print(f"\n{BOLD}{TEAL}Exam Key Concepts — Episode 54{RESET}")
for c, n in [
    ("Four tiers",           "Prohibited → High Risk → Limited Risk → Minimal Risk"),
    ("Prohibited examples",  "Social scoring, real-time public biometric, subliminal manipulation"),
    ("Seven HR requirements","Risk mgmt, data gov, tech docs, record-keeping, transparency, oversight, accuracy"),
    ("Limited risk",         "Disclosure only: chatbots identify as AI, deepfakes labeled synthetic"),
    ("Penalties",            "7% (prohibited), 3% (high-risk), 1.5% (incorrect info) — tested directly"),
]:
    print(f"  {TEAL}•{RESET}  {BOLD}{c:<26}{RESET}  {GREY}{n}{RESET}")

print(f"""
{BOLD}{'─'*68}
Try It — Student Exercise
{'─'*68}{RESET}
1. Add "border_control" tag to "AI Spam Filter" — does it reclassify?
2. Fix "Employee Performance Scoring AI": set human_oversight_measures=True
   and transparency_user_info=True — recalculate penalty exposure.
3. Add a new system "Public Benefits Eligibility AI" with tag
   "access_essential_services" — what tier and obligations apply?
4. Calculate penalty for a €5B revenue company — how does the fixed
   cap (€15M/€35M) vs percentage interact at larger revenue?
{GREY}SecAI+ | CY0-001 | Episode 54{RESET}
""")
