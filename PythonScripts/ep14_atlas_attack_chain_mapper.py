"""
atlas_attack_chain_mapper.py
SecAI+ Episode 14 — MITRE ATLAS and Adversarial Techniques

CONCEPT: Simulates an adversarial attack chain across 3 lifecycle stages.
Maps each technique to its ATLAS category, identifies control gaps,
and shows how defense-in-depth breaks the chain.

REQUIREMENTS: Python 3.10+ | No external libraries
RUN: python atlas_attack_chain_mapper.py
"""
import time, sys

GREEN="\033[92m"; CYAN="\033[96m"; YELLOW="\033[93m"; RED="\033[91m"
BOLD="\033[1m"; RESET="\033[0m"; MAGENTA="\033[95m"; BLUE="\033[94m"

# ── Controls toggle — set to True to enable, False to disable ─────────────
CONTROLS_ENABLED = {
    "rate_limiting":          True,   # Set False to allow extraction
    "output_restriction":     True,   # Set False to allow full output
    "adversarial_testing":    False,  # Set True to catch adversarial examples
    "training_validation":    False,  # Set True to catch supply chain
    "input_guardrails":       True,
}

# ── Attack chain definition ───────────────────────────────────────────────
ATTACK_CHAIN = [
    {
        "stage":     1,
        "phase":     "Reconnaissance",
        "layer":     "Inference Interface",
        "technique": "API Probing",
        "atlas":     "AML.T0034 — Model Inference API Access",
        "goal":      "Observe response patterns, identify decision boundaries",
        "blocked_by": None,  # No control blocks reconnaissance completely
        "detection":  "Anomalous query volume monitoring",
    },
    {
        "stage":     2,
        "phase":     "Model Extraction",
        "layer":     "Model Layer",
        "technique": "Systematic Query Collection",
        "atlas":     "AML.T0005 — Model Stealing",
        "goal":      "Replicate model behavior via input-output pairs",
        "blocked_by": "rate_limiting",
        "detection":  "Rate limiting + query pattern analysis",
    },
    {
        "stage":     3,
        "phase":     "Offline Analysis",
        "layer":     "Model Layer",
        "technique": "Substitute Model Training",
        "atlas":     "AML.T0031 — Craft Adversarial Data (offline)",
        "goal":      "Identify adversarial example patterns from substitute model",
        "blocked_by": "output_restriction",
        "detection":  "Output restriction reduces substitute model fidelity",
    },
    {
        "stage":     4,
        "phase":     "Adversarial Exploitation",
        "layer":     "Inference Interface",
        "technique": "Adversarial Example Deployment",
        "atlas":     "AML.T0015 — Evade ML Model",
        "goal":      "Evade detection by exploiting decision boundary gaps",
        "blocked_by": "adversarial_testing",
        "detection":  "Pre-deployment adversarial robustness testing",
    },
]

SUPPLY_CHAIN_CHAIN = [
    {
        "stage":     1,
        "phase":     "Supply Chain Compromise",
        "layer":     "Data Layer",
        "technique": "Compromised Pre-trained Model",
        "atlas":     "AML.T0010 — ML Supply Chain Compromise",
        "goal":      "Deliver backdoored base model to target organization",
        "blocked_by": "training_validation",
        "detection":  "Integrity verification of external model components",
    },
    {
        "stage":     2,
        "phase":     "Backdoor Installation",
        "layer":     "Data Layer",
        "technique": "Backdoor Trigger Embedding",
        "atlas":     "AML.T0020 — Backdoor ML Model",
        "goal":      "Embed trigger pattern in model weights; passes all standard tests",
        "blocked_by": "training_validation",
        "detection":  "Adversarial robustness testing with trigger probing",
    },
    {
        "stage":     3,
        "phase":     "Trigger Activation",
        "layer":     "Inference Interface",
        "technique": "Backdoor Trigger Input",
        "atlas":     "AML.T0020 — Backdoor ML Model (activation)",
        "goal":      "Send trigger to activate attacker-controlled output",
        "blocked_by": "input_guardrails",
        "detection":  "Input pattern monitoring for known trigger signatures",
    },
]

def chain_result(chain, controls):
    """Simulate chain execution, return stage where blocked (or None if succeeds)."""
    for step in chain:
        blocker = step["blocked_by"]
        if blocker and controls.get(blocker, False):
            return step["stage"], step, "BLOCKED"
    return None, chain[-1], "SUCCEEDED"

def run():
    print(f"\n{CYAN}{'═'*70}{RESET}")
    print(f"{BOLD}{CYAN}  SecAI+ Ep14 — MITRE ATLAS Attack Chain Mapper{RESET}")
    print(f"{CYAN}{'═'*70}{RESET}\n")

    print(f"  {BOLD}Active controls:{RESET}")
    for ctrl, enabled in CONTROLS_ENABLED.items():
        color = GREEN if enabled else YELLOW
        status = "✓ ENABLED" if enabled else "✗ DISABLED"
        print(f"    {color}{status:<12}{RESET}  {ctrl}")
    print()
    time.sleep(0.5)

    for chain_name, chain in [("Chain 1: Extraction → Adversarial Evasion", ATTACK_CHAIN),
                                ("Chain 2: Supply Chain → Backdoor Activation", SUPPLY_CHAIN_CHAIN)]:
        print(f"{CYAN}{'─'*70}{RESET}")
        print(f"\n  {BOLD}{MAGENTA}▶ {chain_name}{RESET}\n")
        time.sleep(0.3)

        blocked_stage, blocked_step, outcome = chain_result(chain, CONTROLS_ENABLED)

        for step in chain:
            is_blocked = blocked_stage == step["stage"]
            beyond     = blocked_stage is not None and step["stage"] > blocked_stage

            if beyond:
                status_color = CYAN
                status_icon  = "  ○"
                status_label = "(not reached)"
            elif is_blocked:
                status_color = GREEN
                status_icon  = "  ✓ BLOCKED"
                status_label = f"by: {step['blocked_by']}"
            else:
                status_color = RED
                status_icon  = "  ✗ PROCEEDS"
                status_label = f"gap: no control"

            print(f"  {BOLD}Stage {step['stage']}: {step['phase']}{RESET}  [{step['layer']}]")
            print(f"    Technique:  {CYAN}{step['technique']}{RESET}")
            print(f"    ATLAS:      {step['atlas']}")
            print(f"    Goal:       {step['goal']}")
            print(f"    {status_color}{status_icon}  {status_label}{RESET}")
            print()
            time.sleep(0.2)

        rc = GREEN if outcome == "BLOCKED" else RED
        print(f"  {BOLD}Chain outcome: {rc}{outcome}{RESET}")
        if outcome == "SUCCEEDED":
            print(f"  {RED}⚠  Attacker achieved objective: {chain[-1]['goal']}{RESET}")
            print(f"  {YELLOW}   Add control: {chain[-1]['detection']}{RESET}")
        else:
            print(f"  {GREEN}   Chain broken at Stage {blocked_stage} by: {blocked_step['blocked_by']}{RESET}")
        print()

    # Exam concepts
    print(f"{CYAN}{'═'*70}{RESET}")
    print(f"\n  {BOLD}EXAM KEY CONCEPTS:{RESET}\n")
    concepts = [
        ("ATLAS vs OWASP",  "OWASP names the vulnerability; ATLAS describes the technique"),
        ("Backdoor",        "Passes all standard tests — only activates on trigger; hardest to detect"),
        ("Attack chains",   "Initial foothold → intermediate technique → final objective"),
        ("Control gaps",    "Appear at stage transitions — defense-in-depth covers each stage"),
        ("Extraction",      "Rate limiting is the primary control — reduces substitute model fidelity"),
    ]
    for term, tip in concepts:
        print(f"  {BOLD}{CYAN}{term:<18}{RESET} {tip}")
    print(f"\n{CYAN}{'═'*70}{RESET}")
    print(f"\n  {BOLD}{CYAN}TRY IT:{RESET}")
    print(f"  Set CONTROLS_ENABLED['rate_limiting'] = False.")
    print(f"  Observe Chain 1 proceed to Stage 3 before being blocked.\n")
    print(f"{CYAN}{'═'*70}{RESET}\n")

if __name__ == "__main__":
    try: run()
    except KeyboardInterrupt: print("\n  Demo interrupted."); sys.exit(0)
