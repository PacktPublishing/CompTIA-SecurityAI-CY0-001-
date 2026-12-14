"""
lifecycle_risk_scanner.py
SecAI+ Episode 10 — AI Lifecycle Security and Human Oversight

CONCEPT: Reads a model configuration dictionary and scans it against
all 7 MDLC phases, producing a PASS/WARN/FAIL report for each phase
based on what security properties are present or missing.

REQUIREMENTS: Python 3.10+ | No external libraries
RUN: python lifecycle_risk_scanner.py
"""
import time, sys, json

GREEN="\033[92m"; CYAN="\033[96m"; YELLOW="\033[93m"
RED="\033[91m"; BOLD="\033[1m"; RESET="\033[0m"; DIM="\033[2m"

def sep(c="─"): print(CYAN+c*68+RESET)

# ── Model configuration — edit this to test different scenarios ───────────
MODEL_CONFIG = {
    # Phase 1: Business Use Case
    "use_case_document":          True,
    "impact_assessment":          True,
    "regulatory_triggers_mapped": True,
    "corporate_alignment_signed": False,   # ← missing

    # Phase 2: Data Collection
    "data_classified":            True,
    "data_provenance_documented": True,
    "data_integrity_hash":        True,
    "bias_assessment_complete":   False,   # ← missing

    # Phase 3: Model Development
    "threat_model_completed":     True,
    "training_pipeline_secured":  True,
    "version_control_enabled":    True,
    "reproducibility_verified":   False,   # ← missing

    # Phase 4: TEVV
    "accuracy_test_passed":       True,
    "fairness_test_passed":       False,   # ← FAIL
    "adversarial_robustness_score": 67,    # ← below 80 threshold → FAIL
    "hallucination_test_passed":  True,

    # Phase 5: Deployment
    "access_controls_configured": True,
    "encryption_in_transit":      True,
    "prompt_guardrails_active":   True,
    "canary_rollout_configured":  False,   # ← missing
    "rollback_trigger_defined":   True,

    # Phase 6: Monitoring
    "drift_detection_active":     True,
    "log_monitoring_active":      True,
    "cost_monitoring_active":     False,   # ← missing
    "ir_integration_complete":    True,

    # Phase 7: Feedback & Iteration
    "human_review_loop_defined":  True,
    "retraining_governance_doc":  False,   # ← missing
    "tevv_required_on_update":    True,

    # Human oversight model
    "oversight_model":            "HOTL",
    "hitl_gates_for_high_risk":   False,   # ← FAIL — HOTL but no HITL for high-risk actions
}

TEVV_ROBUSTNESS_THRESHOLD = 80

PHASES = [
    {
        "num": 1, "name": "Business Use Case Definition",
        "checks": [
            ("use_case_document",          True,  "FAIL", "Use case document required before development begins"),
            ("impact_assessment",          True,  "FAIL", "Impact assessment mandatory — defines risk scope"),
            ("regulatory_triggers_mapped", True,  "WARN", "Regulatory trigger mapping missing — compliance risk"),
            ("corporate_alignment_signed", True,  "WARN", "Corporate alignment not signed off — governance gap"),
        ],
    },
    {
        "num": 2, "name": "Data Collection & Preparation",
        "checks": [
            ("data_classified",            True,  "FAIL", "Data must be classified before training"),
            ("data_provenance_documented", True,  "WARN", "Provenance documentation required for supply chain audit"),
            ("data_integrity_hash",        True,  "WARN", "Integrity hash missing — modification undetectable"),
            ("bias_assessment_complete",   True,  "WARN", "Bias assessment incomplete — systematic blind spots possible"),
        ],
    },
    {
        "num": 3, "name": "Model Development & Selection",
        "checks": [
            ("threat_model_completed",     True,  "FAIL", "Threat model required — OWASP + MITRE ATLAS"),
            ("training_pipeline_secured",  True,  "FAIL", "Training pipeline security required"),
            ("version_control_enabled",    True,  "WARN", "Version control required for reproducibility"),
            ("reproducibility_verified",   True,  "WARN", "Reproducibility not verified — cannot rebuild from known-good state"),
        ],
    },
    {
        "num": 4, "name": "Evaluation & Validation (TEVV)",
        "checks": [
            ("accuracy_test_passed",       True,  "FAIL", "Accuracy test must pass before deployment"),
            ("fairness_test_passed",       True,  "FAIL", "Fairness/bias test required — systematic discrimination risk"),
            ("hallucination_test_passed",  True,  "FAIL", "Hallucination test required for generative models"),
        ],
    },
    {
        "num": 5, "name": "Deployment",
        "checks": [
            ("access_controls_configured", True,  "FAIL", "Access controls mandatory before production exposure"),
            ("encryption_in_transit",      True,  "FAIL", "Encryption in transit required"),
            ("prompt_guardrails_active",   True,  "WARN", "Guardrails required for LLM deployments"),
            ("canary_rollout_configured",  True,  "WARN", "Canary rollout recommended — enables safe staged deployment"),
            ("rollback_trigger_defined",   True,  "WARN", "Rollback trigger required for automated incident response"),
        ],
    },
    {
        "num": 6, "name": "Monitoring & Maintenance",
        "checks": [
            ("drift_detection_active",     True,  "FAIL", "Drift detection required — behavior changes post-deployment"),
            ("log_monitoring_active",      True,  "FAIL", "Log monitoring required for auditability"),
            ("cost_monitoring_active",     True,  "WARN", "Cost monitoring missing — abuse via excessive API calls undetected"),
            ("ir_integration_complete",    True,  "WARN", "IR integration required to plug AI incidents into existing response"),
        ],
    },
    {
        "num": 7, "name": "Feedback & Iteration",
        "checks": [
            ("human_review_loop_defined",  True,  "WARN", "Human review loop required before feedback incorporation"),
            ("retraining_governance_doc",  True,  "WARN", "Retraining governance documentation missing"),
            ("tevv_required_on_update",    True,  "FAIL", "TEVV must be required on every model update — non-negotiable"),
        ],
    },
]

def check_tevv_robustness(config):
    score = config.get("adversarial_robustness_score", 0)
    if score < TEVV_ROBUSTNESS_THRESHOLD:
        return ("FAIL", f"Adversarial robustness {score}% below threshold ({TEVV_ROBUSTNESS_THRESHOLD}%). "
                        f"Model cannot deploy until retested after hardening.")
    return ("PASS", f"Adversarial robustness {score}% meets threshold.")

def check_oversight(config):
    model = config.get("oversight_model", "NONE")
    hitl_gates = config.get("hitl_gates_for_high_risk", False)
    if model == "HOTL" and not hitl_gates:
        return ("FAIL", f"Oversight model is HOTL but no HITL gates configured for high-risk actions. "
                        f"High-risk decisions (identity changes, financial actions) require human approval.")
    if model not in ("HITL", "HOTL", "GOVERNANCE"):
        return ("FAIL", f"No valid oversight model configured.")
    return ("PASS", f"Oversight model: {model}" + (" with HITL gates for high-risk actions" if hitl_gates else ""))

STATUS_COLOR = {"PASS": GREEN, "WARN": YELLOW, "FAIL": RED}
STATUS_ICON  = {"PASS": "✔", "WARN": "⚠", "FAIL": "✘"}

def run():
    sep("═")
    print(f"{BOLD}{CYAN}  SecAI+ Episode 10 — Lifecycle Risk Scanner{RESET}")
    print(f"  Scanning model configuration against all 7 MDLC phases")
    sep("═")
    print()

    all_results = []

    for phase in PHASES:
        sep()
        print(f"  {BOLD}Phase {phase['num']}: {phase['name']}{RESET}\n")
        time.sleep(0.3)

        phase_results = []
        for key, expected, fail_level, message in phase["checks"]:
            actual = MODEL_CONFIG.get(key)
            if actual == expected:
                status = "PASS"
                detail = None
            else:
                status = fail_level
                detail = message
            icon  = STATUS_ICON[status]
            color = STATUS_COLOR[status]
            label = key.replace("_", " ")
            print(f"  {color}{icon}{RESET}  {label:<40} {color}[{status}]{RESET}")
            if detail:
                print(f"     {YELLOW}↳ {detail}{RESET}")
            phase_results.append(status)

        # Special checks for Phase 4 (robustness) and oversight
        if phase["num"] == 4:
            status, msg = check_tevv_robustness(MODEL_CONFIG)
            icon = STATUS_ICON[status]; color = STATUS_COLOR[status]
            print(f"  {color}{icon}{RESET}  {'adversarial robustness score':<40} {color}[{status}]{RESET}")
            if status != "PASS":
                print(f"     {YELLOW}↳ {msg}{RESET}")
            phase_results.append(status)

        if phase["num"] == 7:
            status, msg = check_oversight(MODEL_CONFIG)
            icon = STATUS_ICON[status]; color = STATUS_COLOR[status]
            print(f"  {color}{icon}{RESET}  {'human oversight model configured':<40} {color}[{status}]{RESET}")
            if status != "PASS":
                print(f"     {YELLOW}↳ {msg}{RESET}")
            phase_results.append(status)

        phase_fail = "FAIL" if "FAIL" in phase_results else "WARN" if "WARN" in phase_results else "PASS"
        all_results.append((phase["num"], phase["name"], phase_fail,
                             phase_results.count("FAIL"), phase_results.count("WARN")))
        print()
        time.sleep(0.2)

    # Final report
    sep("═")
    print(f"\n  {BOLD}LIFECYCLE SECURITY REPORT{RESET}\n")
    sep()

    total_fails = sum(f for _,_,_,f,_ in all_results)
    total_warns = sum(w for _,_,_,_,w in all_results)

    for num, name, status, fails, warns in all_results:
        color = STATUS_COLOR[status]; icon = STATUS_ICON[status]
        print(f"  {color}{icon}  Phase {num}: {name:<40}{RESET} "
              f"{RED}{fails}F{RESET} {YELLOW}{warns}W{RESET}")

    print()
    verdict_color = RED if total_fails > 0 else YELLOW if total_warns > 0 else GREEN
    verdict = "MODEL BLOCKED — LIFECYCLE VIOLATIONS FOUND" if total_fails > 0 else \
              "MODEL CONDITIONAL — WARNINGS REQUIRE REVIEW" if total_warns > 0 else \
              "MODEL CLEARED — ALL LIFECYCLE CHECKS PASSED"
    print(f"  {BOLD}Verdict: {verdict_color}{verdict}{RESET}")
    print(f"  {RED}{total_fails} failures{RESET}  {YELLOW}{total_warns} warnings{RESET}\n")

    sep("═")
    print(f"\n  {BOLD}EXAM KEY CONCEPTS:{RESET}\n")
    concepts = [
        ("MDLC",           "Model Development Lifecycle — 7 phases, security at each"),
        ("TEVV gate",       "Mandatory validation — blocks deployment on failure"),
        ("HITL",           "Human-in-the-Loop — approve before action (high-risk)"),
        ("HOTL",           "Human-on-the-Loop — monitor while acting (medium-risk)"),
        ("Drift detection", "Monitors behavioral change post-deployment"),
        ("Phase mapping",  "Symptom → phase → control is the exam scenario pattern"),
    ]
    for term, defn in concepts:
        print(f"  {CYAN}{BOLD}{term:<18}{RESET} {defn}")
    print()
    sep("═")
    print(f"\n  {BOLD}{CYAN}TRY IT:{RESET} Fix all FAIL items in MODEL_CONFIG (set to True/correct values).")
    print(f"  Re-run and watch the verdict change. Then deliberately break Phase 4")
    print(f"  by setting adversarial_robustness_score to 50 — observe the block.\n")
    sep("═")

if __name__ == "__main__":
    try:
        run()
    except KeyboardInterrupt:
        print("\n  Demo interrupted.")
        sys.exit(0)
