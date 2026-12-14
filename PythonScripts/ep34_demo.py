#!/usr/bin/env python3
"""
SecAI+ CY0-001 | Episode 34 Demo
Compensating Control Mapping and Defense-in-Depth Alignment
────────────────────────────────────────────────────────────
Domain 2 Capstone: Takes a scenario description, maps it to the
correct AI attack vector and layer, evaluates existing controls
for coverage gaps, recommends aligned compensating controls,
and scores the overall defense-in-depth posture.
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
    icons = {"PASS":f"{GREEN}[PASS]{RESET}","WARN":f"{YELLOW}[WARN]{RESET}",
             "FAIL":f"{RED}[FAIL]{RESET}","MAP":f"{TEAL}[MAP]{RESET}"}
    icon = icons.get(status, f"{BLUE}[INFO]{RESET}")
    print(f"  {icon}  {label:<42}  {GREY}{detail}{RESET}")
    time.sleep(0.04)

def section(t):
    print(f"\n{BOLD}{BLUE}▶  {t}{RESET}")

# ── Defense-in-depth layer registry ──────────────────────────────────────
LAYERS = {
    "data":           "Data layer — datasets, embeddings, training corpora",
    "model":          "Model layer — weights, training pipeline, evaluation",
    "interface":      "Interface layer — prompt handling, gateway, API",
    "integration":    "Integration layer — agents, tools, external connectors",
    "infrastructure": "Infrastructure layer — compute, network, storage",
}

# ── Attack vector → layer + control category mapping ─────────────────────
ATTACK_CONTROL_MAP = {
    "injection": {
        "layer":      "interface",
        "primary_controls": [
            "Prompt firewall with semantic filtering",
            "Context segmentation (system vs user prompt isolation)",
            "Input validation and sanitization",
            "Post-inference output verification",
        ],
        "compensating_controls": [
            "Human-in-the-loop approval for high-risk queries",
            "Enhanced monitoring thresholds on override patterns",
            "Temporary narrowing of model capability scope",
        ],
        "misaligned_controls": ["Increasing encryption at rest", "Adding rate limits", "GPU isolation"],
    },
    "poisoning": {
        "layer":      "data",
        "primary_controls": [
            "Cryptographic hash monitoring for dataset integrity",
            "Controlled ingestion pipelines with approval workflows",
            "Fine-tuning access restrictions (write privilege separation)",
            "Version-controlled datasets with rollback capability",
        ],
        "compensating_controls": [
            "Stricter version control and model rollback",
            "Enhanced fine-tuning audit trails",
            "Temporary suspension of external data ingestion",
        ],
        "misaligned_controls": ["Prompt firewall changes", "Rate limiting", "TLS configuration"],
    },
    "extraction": {
        "layer":      "interface",
        "primary_controls": [
            "Rate limiting and per-user token quotas",
            "Output restriction (reduce specificity of responses)",
            "API authentication tightening",
            "Query structure anomaly detection",
        ],
        "compensating_controls": [
            "Temporary endpoint throttling during investigation",
            "Increased behavioral fingerprinting sensitivity",
            "Emergency quota reduction for affected identities",
        ],
        "misaligned_controls": ["Dataset encryption", "Fine-tuning access controls", "GPU isolation"],
    },
    "excessive_agency": {
        "layer":      "integration",
        "primary_controls": [
            "Scoped tool permissions and command allowlists",
            "Time-bound access tokens for agent credentials",
            "Human-in-the-loop approval checkpoints",
            "Sandboxed execution environments",
        ],
        "compensating_controls": [
            "Progressive privilege escalation with manual approval",
            "Enhanced agent action logging and rollback capability",
            "Temporary suspension of autonomous execution",
        ],
        "misaligned_controls": ["Prompt filtering", "Dataset validation", "TLS enforcement"],
    },
    "resource_abuse": {
        "layer":      "infrastructure",
        "primary_controls": [
            "Token ceilings and daily quota enforcement",
            "Burst detection and behavioral fingerprinting",
            "Cross-layer resource correlation telemetry",
            "Cost anomaly alerting with escalation workflows",
        ],
        "compensating_controls": [
            "Temporary throttling policies during abuse investigation",
            "Emergency quota reduction for suspect identities",
            "Coordinated response with financial and security teams",
        ],
        "misaligned_controls": ["Prompt firewall changes", "Dataset integrity checks", "Model retraining"],
    },
    "infrastructure_compromise": {
        "layer":      "infrastructure",
        "primary_controls": [
            "Network micro-segmentation between AI components",
            "Service-to-service mutual TLS authentication",
            "Infrastructure as Code with change management",
            "East-west traffic monitoring",
        ],
        "compensating_controls": [
            "Emergency network isolation of compromised segments",
            "Rollback to last known-good IaC configuration",
            "Temporary shutdown of inter-service non-essential traffic",
        ],
        "misaligned_controls": ["Prompt filtering", "Bias auditing", "Token limits"],
    },
}

# ── Defense-in-depth posture: controls present per layer ─────────────────
@dataclass
class AIPosture:
    name: str
    data_controls:           list = field(default_factory=list)
    model_controls:          list = field(default_factory=list)
    interface_controls:      list = field(default_factory=list)
    integration_controls:    list = field(default_factory=list)
    infrastructure_controls: list = field(default_factory=list)

    def controls_for_layer(self, layer: str) -> list:
        return getattr(self, f"{layer}_controls", [])

    def layer_score(self, layer: str) -> int:
        return len(self.controls_for_layer(layer))

    def total_score(self) -> int:
        return sum(self.layer_score(l) for l in LAYERS)

    def weakest_layer(self) -> str:
        return min(LAYERS, key=lambda l: self.layer_score(l))


# ── Scenario mapper ───────────────────────────────────────────────────────
def map_scenario(scenario_name: str, attack_vector: str, posture: AIPosture):
    """Evaluate a scenario against the posture and recommend controls."""
    mapping = ATTACK_CONTROL_MAP.get(attack_vector)
    if not mapping:
        print(f"  {RED}Unknown attack vector: {attack_vector}{RESET}")
        return

    layer = mapping["layer"]
    existing = posture.controls_for_layer(layer)
    primary  = mapping["primary_controls"]
    comps    = mapping["compensating_controls"]
    misalign = mapping["misaligned_controls"]

    print(f"\n{BOLD}Scenario: {scenario_name}{RESET}")
    print(f"  {TEAL}Attack vector: {attack_vector.upper()}  →  Layer: {LAYERS[layer]}{RESET}")

    section("Primary Control Coverage")
    gaps = []
    for ctrl in primary:
        covered = any(e.lower() in ctrl.lower() or ctrl.lower() in e.lower() for e in existing)
        check(ctrl[:50], "PASS" if covered else "FAIL",
              "covered" if covered else "GAP — not in current posture")
        if not covered:
            gaps.append(ctrl)

    if gaps:
        section("Recommended Compensating Controls (immediate)")
        for comp in comps:
            print(f"  {YELLOW}→{RESET}  {comp}")

    section("Misaligned Controls to Avoid")
    for m in misalign:
        print(f"  {RED}✗{RESET}  {GREY}{m} — does not address this attack vector{RESET}")

    coverage = (len(primary) - len(gaps)) / len(primary) * 100
    col = GREEN if coverage >= 75 else (YELLOW if coverage >= 50 else RED)
    print(f"\n  Layer coverage: {col}{coverage:.0f}%{RESET}  "
          f"({len(primary)-len(gaps)}/{len(primary)} primary controls present)")


# ── Define AI deployment postures ─────────────────────────────────────────
POSTURE_A = AIPosture(
    name="SecOps AI Platform v2 — current state",
    data_controls=[
        "AES-256 encryption at rest",
        "dataset hash monitoring",
        "version-controlled datasets",
    ],
    model_controls=[
        "adversarial training",
        "confidence calibration",
        "regression benchmarking",
    ],
    interface_controls=[
        "prompt firewall with semantic filtering",
        "rate limiting",
        "API authentication (OAuth2)",
        "token ceilings per request",
    ],
    integration_controls=[
        "scoped tool permissions",
        "time-bound access tokens",
    ],
    infrastructure_controls=[
        "network micro-segmentation",
        "mTLS service-to-service",
    ],
)


# ── Run full scenario battery ─────────────────────────────────────────────
banner("SecAI+  |  Episode 34  |  Defense-in-Depth Control Mapper")
print(f"  Target posture: {BOLD}{POSTURE_A.name}{RESET}")

# Score each layer
section("Current Defense-in-Depth Layer Scores")
for layer, desc in LAYERS.items():
    score = POSTURE_A.layer_score(layer)
    col = GREEN if score >= 3 else (YELLOW if score >= 2 else RED)
    controls_list = ", ".join(POSTURE_A.controls_for_layer(layer)) or "none"
    check(f"{layer.capitalize()} layer",
          "PASS" if score >= 3 else ("WARN" if score >= 2 else "FAIL"),
          f"{col}{score} control(s){RESET}: {controls_list[:55]}")

print(f"\n  Weakest layer: {RED}{POSTURE_A.weakest_layer().upper()}{RESET}")
print(f"  Total controls: {POSTURE_A.total_score()}")

# Map four scenarios against the posture
SCENARIOS = [
    ("Prompt override bypassed safety instructions",      "injection"),
    ("Training dataset misclassification post-retrain",   "poisoning"),
    ("Competitor replicating decision boundary behavior", "extraction"),
    ("AI agent executed unauthorized account deletion",   "excessive_agency"),
]

banner("Scenario Control Mapping")
for scenario_name, vector in SCENARIOS:
    map_scenario(scenario_name, vector, POSTURE_A)

# Priority matrix
banner("Risk Prioritization Matrix")
section("Ranked by impact severity (high → low)")
priorities = [
    ("Unauthorized model retraining",       "data",      "CRITICAL", "Dataset integrity + fine-tuning access controls"),
    ("Sensitive dataset exposure",          "data",      "CRITICAL", "Encryption at rest + data access governance"),
    ("Prompt injection / data exfiltration","interface", "HIGH",     "Prompt firewall + context segmentation"),
    ("Model extraction",                    "interface", "HIGH",     "Rate limiting + output restriction"),
    ("Excessive agent agency",              "integration","HIGH",    "Tool scoping + HITL + time-bound tokens"),
    ("Infrastructure lateral movement",     "infra",     "MEDIUM",   "Micro-segmentation + mTLS + IaC governance"),
    ("Cost amplification",                  "infra",     "MEDIUM",   "Token quotas + burst detection + cost alerting"),
]

for item, layer, severity, controls in priorities:
    col = RED if severity == "CRITICAL" else (YELLOW if severity == "HIGH" else BLUE)
    print(f"  {col}{severity:<10}{RESET}  {item:<42}  {GREY}→ {controls}{RESET}")

banner("Domain 2 Capstone — Key Principles")
principles = [
    ("1. Layer first",        "Identify the compromised layer before selecting controls"),
    ("2. Align precisely",    "Match control to attack vector — misalignment wastes resources"),
    ("3. Compensate gaps",    "Deploy temporary compensating controls while fixing root cause"),
    ("4. Layer all defenses", "No single control is sufficient — coordinate across all layers"),
    ("5. Prioritize by impact","Apply limited capacity to highest-consequence exposures first"),
]
for num, principle in principles:
    print(f"  {TEAL}{BOLD}{num:<18}{RESET}  {principle}")

print(f"""
{BOLD}{'─'*68}
Try It — Student Exercise
{'─'*68}{RESET}
1. Add "human-in-the-loop approval checkpoints" to POSTURE_A.integration_controls
   and rerun the excessive_agency scenario — observe coverage improve.

2. Remove "rate limiting" from interface_controls and rerun the extraction
   scenario — observe the primary control gap appear.

3. Create a new AIPosture with minimal controls (1 per layer) and run
   all four scenarios to see the full gap analysis.

4. Add a new scenario: ("RAG document injection via retrieved corpus", "poisoning")
   and verify the data-layer controls are mapped correctly.

{GREY}SecAI+ | CY0-001 | Episode 34 | Domain 2 Complete{RESET}
""")
