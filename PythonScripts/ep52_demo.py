#!/usr/bin/env python3
"""
SecAI+ CY0-001 | Episode 52 Demo
AI Risk Categories
───────────────────
Demonstrates all four AI risk categories with realistic
simulations: bias detection across four sources, data leakage
via membership inference, IP protection audit, and autonomous
system risk scoring with graduated oversight requirements.
"""

import time, hashlib, statistics

RESET  = "\033[0m";  BOLD   = "\033[1m"
TEAL   = "\033[36m"; BLUE   = "\033[34m"
GREEN  = "\033[32m"; YELLOW = "\033[33m"
RED    = "\033[31m"; GREY   = "\033[90m"

def banner(t):
    print(f"\n{BOLD}{TEAL}{'─'*66}\n  {t}\n{'─'*66}{RESET}")

def risk(label, level, detail=""):
    cols = {"CRITICAL":RED,"HIGH":RED,"MEDIUM":YELLOW,"LOW":GREY,"MITIGATED":GREEN}
    col = cols.get(level, GREY)
    print(f"  {col}[{level}]{RESET}  {label:<44}  {GREY}{detail}{RESET}")
    time.sleep(0.04)

def section(t):
    print(f"\n{BOLD}{BLUE}▶  {t}{RESET}")

banner("SecAI+  |  Episode 52  |  AI Risk Categories Assessment")

# ─── 1. Bias Risk ─────────────────────────────────────────────────────────
section("Risk Category 1 — Bias Risk")

print(f"  {GREY}Evaluating bias sources in threat detection model:{RESET}\n")

BIAS_SOURCES = [
    {
        "source": "Training data bias",
        "finding": "75% of labeled threat examples from US-based incidents — other regions underrepresented",
        "risk_level": "HIGH",
        "control": "Diversify training data with global incident sources",
    },
    {
        "source": "Label bias",
        "finding": "Historical analyst labels show 23% higher threat classification for users in certain job codes",
        "risk_level": "HIGH",
        "control": "Blind labeling review + inter-annotator agreement scoring",
    },
    {
        "source": "Feedback loop bias",
        "finding": "Model flags → analysts investigate flagged users → more threat data from flagged groups → amplification",
        "risk_level": "MEDIUM",
        "control": "Random sampling audit cohort independent of model flags",
    },
    {
        "source": "Algorithmic bias",
        "finding": "Tree-based model splits favor high-frequency features — rare-but-legitimate behaviors over-flagged",
        "risk_level": "MEDIUM",
        "control": "Feature importance audit + balanced class weighting",
    },
]

for b in BIAS_SOURCES:
    risk(f"{b['source']}: {b['finding'][:36]}", b["risk_level"], b["control"][:45])

# Fairness metric check
GROUP_FPR = {"US_based": 0.04, "EU_based": 0.12, "APAC_based": 0.15, "LATAM_based": 0.13}
max_fpr = max(GROUP_FPR.values()); min_fpr = min(GROUP_FPR.values())
disparity = max_fpr - min_fpr
print(f"\n  Fairness check — FPR disparity: {RED if disparity>0.08 else GREEN}{disparity:.0%}{RESET}")
for group, fpr in GROUP_FPR.items():
    col = RED if fpr > min_fpr + 0.05 else GREEN
    print(f"    {group:<16} FPR={col}{fpr:.0%}{RESET}")

# ─── 2. Data Leakage Risk ─────────────────────────────────────────────────
section("Risk Category 2 — Data Leakage Risk")

print(f"  {GREY}Simulating membership inference attack on threat model:{RESET}\n")

# Training data membership inference (simplified simulation)
TRAINING_HASHES = {
    hashlib.md5(f"emp_{i}_behavior".encode()).hexdigest()[:8]
    for i in range(1, 101)
}

PROBE_QUERIES = [
    ("emp_47_behavior",  True,  "in training set"),
    ("emp_200_behavior", False, "NOT in training set"),
    ("emp_83_behavior",  True,  "in training set"),
    ("emp_999_behavior", False, "NOT in training set"),
]

correct_inferences = 0
for query, actually_in, label in PROBE_QUERIES:
    query_hash = hashlib.md5(query.encode()).hexdigest()[:8]
    inferred_in = query_hash in TRAINING_HASHES
    correct = inferred_in == actually_in
    if correct: correct_inferences += 1
    print(f"  Query: {query:<28}  inferred={'IN ' if inferred_in else 'OUT'}  actual={label}  "
          f"{'✓' if correct else '✗'}")
    time.sleep(0.04)

inf_accuracy = correct_inferences / len(PROBE_QUERIES) * 100
risk(f"Membership inference accuracy: {inf_accuracy:.0f}%",
     "HIGH" if inf_accuracy > 60 else "MEDIUM",
     "model memorization allows attacker to determine if individual was in training data")

# Inference-time leakage
print(f"\n  {GREY}Inference-time leakage checks:{RESET}")
LEAKAGE_CHECKS = {
    "RAG retrieval cross-boundary access": ("HIGH", "user A's behavior profile retrieved for user B context"),
    "Output contains training examples":   ("MEDIUM","response includes verbatim employee behavior snippets"),
    "Model inversion potential":            ("LOW",   "model output dimensionality low — inversion risk limited"),
}
for check_name, (level, detail) in LEAKAGE_CHECKS.items():
    risk(check_name, level, detail)

# ─── 3. Intellectual Property Risk ───────────────────────────────────────
section("Risk Category 3 — Intellectual Property Risk")

IP_RISKS = [
    {
        "direction": "Org IP exposed through outputs",
        "finding": "Model trained on proprietary threat signatures can reproduce them in responses",
        "risk_level": "HIGH",
        "control": "Output filtering for proprietary indicators before delivery",
    },
    {
        "direction": "Model theft via extraction",
        "finding": "API allows unlimited queries — systematic probing could reconstruct decision logic",
        "risk_level": "CRITICAL",
        "control": "Rate limiting + output perturbation + watermarking",
    },
    {
        "direction": "Training data licensing",
        "finding": "Commercial threat intel feeds used in training — license review not completed",
        "risk_level": "HIGH",
        "control": "Legal review of all training data licenses before commercial deployment",
    },
]

for ip in IP_RISKS:
    risk(f"{ip['direction']}: {ip['finding'][:32]}", ip["risk_level"], ip["control"][:45])

# ─── 4. Autonomous System Risk ────────────────────────────────────────────
section("Risk Category 4 — Autonomous System Risk")

print(f"  {GREY}Graduated oversight requirements based on decision stakes:{RESET}\n")

DECISION_TYPES = [
    {
        "action":    "Alert analyst about elevated risk score",
        "automated": True, "impact": "low",
        "hitl": False, "oversight": "Log + periodic review",
        "risk_level": "LOW",
    },
    {
        "action":    "Auto-block user from sensitive data access",
        "automated": True, "impact": "medium",
        "hitl": True, "oversight": "HITL required before execution",
        "risk_level": "MEDIUM",
    },
    {
        "action":    "Automatically suspend user account",
        "automated": True, "impact": "high",
        "hitl": True, "oversight": "Dual approval: Security + HR",
        "risk_level": "HIGH",
    },
    {
        "action":    "Terminate employment based on threat score",
        "automated": False, "impact": "critical",
        "hitl": True, "oversight": "Human decision required — AI advisory only",
        "risk_level": "CRITICAL",
    },
]

print(f"  {'Action':<42} {'Impact':<8} {'HITL':>5} {'Risk'}")
print(f"  {'─'*42} {'─'*8} {'─'*5} {'─'*8}")
for dt in DECISION_TYPES:
    hitl_col = GREEN if dt["hitl"] else (YELLOW if dt["impact"]=="low" else RED)
    imp_col  = RED if dt["impact"] in ("high","critical") else (YELLOW if dt["impact"]=="medium" else GREY)
    print(f"  {dt['action']:<42} "
          f"{imp_col}{dt['impact']:<8}{RESET} "
          f"{hitl_col}{'YES' if dt['hitl'] else 'no':>5}{RESET}  "
          f"{GREY}{dt['oversight'][:30]}{RESET}")
    time.sleep(0.04)

print(f"\n  {BOLD}Governing principle: graduated oversight ∝ decision stakes{RESET}")
print(f"  {GREY}This principle unifies Domain 2 HITL, Domain 3 agent governance, and Domain 4.2 autonomous risk{RESET}")

banner("Risk Summary")
print(f"  Bias risk:             {RED}HIGH{RESET} — training data + label bias + disparity detected")
print(f"  Data leakage risk:     {RED}HIGH{RESET} — membership inference + RAG boundary + model memorization")
print(f"  IP risk:               {RED}CRITICAL{RESET} — extraction attack possible without rate limiting")
print(f"  Autonomous system risk:{YELLOW}MEDIUM{RESET} — HITL present for high-impact, absent for medium-impact")

print(f"""
{BOLD}{'─'*66}
Try It — Student Exercise
{'─'*66}{RESET}
1. Eliminate feedback loop bias: add a random audit cohort to
   BIAS_SOURCES (risk_level="MITIGATED") and observe.
2. Add rate limiting to IP risk controls and change model theft
   risk_level to "MEDIUM" — justified change?
3. Add HITL to "Auto-block user" (set hitl=True at source) and
   observe the graduated oversight improvement.
4. Increase TRAINING_HASHES size to 1000 — does membership
   inference accuracy change? Why or why not?
{GREY}SecAI+ | CY0-001 | Episode 52{RESET}
""")
