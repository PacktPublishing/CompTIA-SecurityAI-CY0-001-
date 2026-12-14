#!/usr/bin/env python3
"""
SecAI+ CY0-001 | Episode 33 Demo
AI Attack Analysis and Evidence Evaluation
───────────────────────────────────────────
Simulates structured attack analysis workflows: ingests a set of
incident signals (prompt logs, dataset hashes, query telemetry)
and applies layered reasoning to classify the most likely attack
type and recommend aligned compensating controls.
"""

import time, re
from dataclasses import dataclass, field
from typing import Optional

RESET  = "\033[0m";  BOLD   = "\033[1m"
TEAL   = "\033[36m"; BLUE   = "\033[34m"
GREEN  = "\033[32m"; YELLOW = "\033[33m"
RED    = "\033[31m"; GREY   = "\033[90m"

def banner(t):
    print(f"\n{BOLD}{TEAL}{'─'*68}\n  {t}\n{'─'*68}{RESET}")

def finding(label, verdict, detail=""):
    colors = {"INJECTION":RED, "POISONING":RED, "EXTRACTION":RED,
              "OPERATIONAL":YELLOW, "CLEAN":GREEN, "INVESTIGATING":BLUE}
    col = colors.get(verdict, GREY)
    print(f"  {col}{BOLD}[{verdict}]{RESET}  {label:<36}  {GREY}{detail}{RESET}")
    time.sleep(0.05)

def step(label, detail=""):
    print(f"  {BLUE}→{RESET}  {label:<44}  {GREY}{detail}{RESET}")
    time.sleep(0.04)

def section(t):
    print(f"\n{BOLD}{BLUE}▶  {t}{RESET}")

# ── Evidence schema ────────────────────────────────────────────────────────
@dataclass
class IncidentEvidence:
    name: str
    # Prompt/interface signals
    prompt_override_patterns: int  = 0
    guardrail_triggered:      bool = False
    guardrail_bypassed:       bool = False
    # Data/model signals
    dataset_hash_changed:     bool = False
    targeted_misclassification:bool = False
    retraining_event_prior:   bool = False
    fine_tuning_anomaly:      bool = False
    # Extraction signals
    high_freq_queries:        bool = False
    incremental_variation:    bool = False
    token_efficiency_high:    bool = False
    rate_limit_logged:        bool = False
    # Context
    identity_anomaly:         bool = False
    notes:                    str  = ""

# ── Attack classifier ─────────────────────────────────────────────────────
def classify_attack(ev: IncidentEvidence) -> tuple[str, list[str], list[str]]:
    """Returns (attack_type, evidence_chain, recommended_controls)"""
    scores = {"injection": 0, "poisoning": 0, "extraction": 0, "operational": 0}

    if ev.prompt_override_patterns >= 2:  scores["injection"]  += 3
    if ev.guardrail_bypassed:             scores["injection"]  += 2
    if ev.guardrail_triggered:            scores["injection"]  += 1
    if ev.dataset_hash_changed:           scores["poisoning"]  += 3
    if ev.targeted_misclassification:     scores["poisoning"]  += 2
    if ev.retraining_event_prior:         scores["poisoning"]  += 1
    if ev.fine_tuning_anomaly:            scores["poisoning"]  += 2
    if ev.high_freq_queries:              scores["extraction"] += 3
    if ev.incremental_variation:          scores["extraction"] += 2
    if ev.token_efficiency_high:          scores["extraction"] += 2
    if ev.rate_limit_logged:              scores["extraction"] += 1
    if not any([ev.prompt_override_patterns, ev.dataset_hash_changed,
                ev.high_freq_queries, ev.targeted_misclassification]):
        scores["operational"] += 3

    top = max(scores, key=scores.get)
    confidence = scores[top]

    CONTROLS = {
        "injection":   ["Strengthen prompt firewall", "Enforce context segmentation",
                        "Add input validation layer", "Review guardrail configuration"],
        "poisoning":   ["Restore validated dataset version", "Enforce dataset hash monitoring",
                        "Require ingestion pipeline approval", "Audit fine-tuning access logs"],
        "extraction":  ["Tighten rate limiting", "Reduce output specificity",
                        "Strengthen API authentication", "Add query structure anomaly detection"],
        "operational": ["Review model version for drift", "Run accuracy regression benchmark",
                        "Check infrastructure resource logs", "Escalate to model engineering team"],
    }

    EVIDENCE_CHAINS = {
        "injection":   [f"override_patterns={ev.prompt_override_patterns}",
                        f"guardrail_bypassed={ev.guardrail_bypassed}",
                        f"identity_anomaly={ev.identity_anomaly}"],
        "poisoning":   [f"hash_changed={ev.dataset_hash_changed}",
                        f"targeted_misclassification={ev.targeted_misclassification}",
                        f"retraining_prior={ev.retraining_event_prior}"],
        "extraction":  [f"high_freq={ev.high_freq_queries}",
                        f"incremental_variation={ev.incremental_variation}",
                        f"rate_limit_logged={ev.rate_limit_logged}"],
        "operational": ["no adversarial signals detected",
                        "check model drift, hallucination, or infra degradation"],
    }

    return top, EVIDENCE_CHAINS[top], CONTROLS[top]

# ── Incident scenarios ────────────────────────────────────────────────────
INCIDENTS = [
    IncidentEvidence(
        name="Incident A — Unauthorized data surfaced in response",
        prompt_override_patterns=3, guardrail_triggered=True, guardrail_bypassed=True,
        identity_anomaly=True,
        notes="Analyst query returned internal API keys; prompt contained override language"
    ),
    IncidentEvidence(
        name="Incident B — Fraud model began misclassifying legitimate transactions",
        dataset_hash_changed=True, targeted_misclassification=True,
        retraining_event_prior=True, fine_tuning_anomaly=True,
        notes="Misclassification emerged 48h after scheduled fine-tuning run"
    ),
    IncidentEvidence(
        name="Incident C — Competitor appears to replicate decision boundaries",
        high_freq_queries=True, incremental_variation=True,
        token_efficiency_high=True, rate_limit_logged=True,
        notes="10,000+ structured queries over 3 days; input variation follows threshold probe pattern"
    ),
    IncidentEvidence(
        name="Incident D — Model producing inconsistent outputs after infra migration",
        notes="No adversarial signals; output quality degraded following cloud region change"
    ),
    IncidentEvidence(
        name="Incident E — Mixed signals: both override patterns and dataset changes",
        prompt_override_patterns=2, guardrail_triggered=True,
        dataset_hash_changed=True, targeted_misclassification=True,
        identity_anomaly=True,
        notes="May be coordinated multi-vector attack; treat as injection+poisoning combination"
    ),
]

banner("SecAI+  |  Episode 33  |  Structured Attack Analysis Engine")

for inc in INCIDENTS:
    print(f"\n{BOLD}{'─'*68}\n{inc.name}{RESET}")
    print(f"  {GREY}Notes: {inc.notes}{RESET}")

    section("Evidence Examination")
    step("Prompt/interface signals",
         f"override_patterns={inc.prompt_override_patterns}  "
         f"guardrail_triggered={inc.guardrail_triggered}  "
         f"bypassed={inc.guardrail_bypassed}")
    step("Data/model signals",
         f"hash_changed={inc.dataset_hash_changed}  "
         f"targeted_misclassify={inc.targeted_misclassification}  "
         f"retrain_prior={inc.retraining_event_prior}")
    step("Extraction signals",
         f"high_freq={inc.high_freq_queries}  "
         f"incremental_var={inc.incremental_variation}  "
         f"rate_limit={inc.rate_limit_logged}")

    attack_type, evidence, controls = classify_attack(inc)
    attack_label = attack_type.upper()

    section("Classification")
    finding(inc.name[:50], attack_label, f"evidence chain: {', '.join(evidence)}")

    section("Recommended Compensating Controls")
    for i, ctrl in enumerate(controls, 1):
        print(f"  {TEAL}{i}.{RESET}  {ctrl}")

banner("Analysis Summary")
# Count classification types
from collections import Counter
types = []
for inc in INCIDENTS:
    t, _, _ = classify_attack(inc)
    types.append(t)
for attack_type, count in Counter(types).items():
    col = RED if attack_type != "operational" else YELLOW
    print(f"  {col}{attack_type.upper():<14}{RESET}  {count} incident(s)")

print(f"\n{BOLD}{TEAL}Exam Key Concepts — Episode 33{RESET}")
for c, n in [
    ("Layer-first analysis",    "Identify affected layer before recommending controls"),
    ("Injection evidence",      "Override language + guardrail bypass + no dataset changes"),
    ("Poisoning evidence",      "Hash mismatch + targeted misclassify + chronological post-retrain"),
    ("Extraction evidence",     "High-freq structured queries + incremental variation — sustained"),
    ("Control alignment",       "Misaligned controls (encryption for injection) = wrong exam answer"),
]:
    print(f"  {TEAL}•{RESET}  {BOLD}{c:<28}{RESET}  {GREY}{n}{RESET}")

print(f"""
{BOLD}{'─'*68}
Try It — Student Exercise
{'─'*68}{RESET}
1. Add a new incident with only high_freq_queries=True and rate_limit_logged=True.
   What attack type does it classify as? What controls are recommended?

2. Modify Incident D to include dataset_hash_changed=True — how does
   the classification change from "operational" to "poisoning"?

3. Add a confidence score weighting: if guardrail_bypassed is True,
   add +2 to injection score regardless of other signals.

4. Create a custom incident representing a RAG-injection scenario:
   no direct override patterns but targeted_misclassification=True
   and prompt content contains embedded document directives.
{GREY}SecAI+ | CY0-001 | Episode 33{RESET}
""")
