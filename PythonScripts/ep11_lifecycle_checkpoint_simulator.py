"""
lifecycle_checkpoint_simulator.py
SecAI+ Episode 11 — Secure AI Lifecycle & Human-Centric Design

DEMO OVERVIEW
─────────────────────────────────────────────────────────────────────────
This script simulates a gated AI deployment pipeline with four lifecycle
checkpoints. Each checkpoint represents a real governance control from the
Model Development Lifecycle (MDLC) covered in Domain 1.3.

The script deliberately fails at the TEVV validation stage to demonstrate
how a halted pipeline triggers automatic rollback — the same logic used
in production AI CI/CD systems.

REQUIREMENTS: Python 3.10+ | No external libraries needed.

HOW TO RUN (Windows PowerShell):
    python lifecycle_checkpoint_simulator.py

HOW TO RUN (macOS/Linux terminal):
    python3 lifecycle_checkpoint_simulator.py

TEACHING POINTS
─────────────────────────────────────────────────────────────────────────
1. Lifecycle gating: each stage must PASS before the next begins
2. TEVV is mandatory — a model that fails validation never reaches deployment
3. Rollback is automatic — no human intervention needed to halt an unsafe pipeline
4. Human approval checkpoints encode accountability into automation
5. The approval_state dict represents the governance record for each stage
─────────────────────────────────────────────────────────────────────────
"""

import time
import sys

# ── ANSI color codes (pure stdlib — no external libraries) ───────────────
GREEN  = "\033[92m"
RED    = "\033[91m"
YELLOW = "\033[93m"
CYAN   = "\033[96m"
BOLD   = "\033[1m"
RESET  = "\033[0m"

# ── Lifecycle checkpoint definitions ────────────────────────────────────
# Each checkpoint is a dict with:
#   name        - display name
#   description - what this gate verifies
#   approver    - who owns this approval (governance accountability)
#   passed      - whether this gate is approved (True/False)
#   remediation - what must happen if the gate fails

CHECKPOINTS = [
    {
        "name": "1. Business Use Case Approval",
        "description": "Risk appetite defined, impact assessment complete, regulatory triggers identified.",
        "approver": "AI Governance Committee",
        "passed": True,
        "remediation": "Complete impact assessment and resubmit for committee approval.",
    },
    {
        "name": "2. Data Classification & Provenance Approval",
        "description": "Training data classified, provenance documented, bias assessment complete, PII minimized.",
        "approver": "Data Security Officer",
        "passed": True,
        "remediation": "Re-run data audit, remediate bias findings, re-document provenance chain.",
    },
    {
        "name": "3. Model Validation (TEVV)",
        "description": "Accuracy, fairness, adversarial robustness, and hallucination testing complete.",
        "approver": "ML Engineering + Security Review",
        "passed": False,       # ← INTENTIONALLY FAILS to demonstrate rollback
        "remediation": "Adversarial robustness score below threshold (62% — required 80%). "
                       "Retrain with expanded adversarial dataset and rerun full TEVV suite.",
    },
    {
        "name": "4. Human Deployment Approval (HITL)",
        "description": "Senior security engineer has reviewed TEVV results and approved production rollout.",
        "approver": "Senior Security Engineer (Human-in-the-Loop)",
        "passed": True,
        "remediation": "Obtain sign-off from designated approver before retrying deployment.",
    },
]

# ── Helper: print a separator ────────────────────────────────────────────
def separator(char="─", width=68):
    print(CYAN + char * width + RESET)

# ── Helper: simulate processing time ────────────────────────────────────
def thinking(label, seconds=0.6):
    print(f"  {YELLOW}⟳  {label}...{RESET}", end="", flush=True)
    time.sleep(seconds)
    print()

# ── Main simulation ─────────────────────────────────────────────────────
def run_simulation():
    separator("═")
    print(f"{BOLD}{CYAN}  SecAI+ Episode 11 — Lifecycle Checkpoint Simulator{RESET}")
    print(f"  Model Development Lifecycle (MDLC) | Domain 1.3")
    separator("═")
    print()

    rollback_triggered = False
    completed_stages   = []

    for i, checkpoint in enumerate(CHECKPOINTS):
        separator()
        print(f"{BOLD}  {checkpoint['name']}{RESET}")
        print(f"  Approver    : {checkpoint['approver']}")
        print(f"  Verifying   : {checkpoint['description']}")
        separator()

        thinking("Running verification checks", 0.8)

        if checkpoint["passed"]:
            print(f"  {GREEN}✔  STATUS: PASS{RESET}")
            completed_stages.append(checkpoint["name"])
            print()
        else:
            print(f"  {RED}✘  STATUS: FAIL — PIPELINE HALTED{RESET}")
            print()
            print(f"  {BOLD}Failure Detail:{RESET}")
            print(f"  {RED}{checkpoint['remediation']}{RESET}")
            print()
            print(f"  {BOLD}Automatic Rollback Triggered:{RESET}")
            thinking("Reverting to last known-good model version", 1.0)
            thinking("Locking deployment pipeline", 0.6)
            thinking("Opening incident ticket: SEC-TEVV-FAIL-001", 0.6)
            thinking("Notifying approver: " + checkpoint["approver"], 0.4)
            print()
            print(f"  {RED}Deployment aborted. Model has NOT reached production.{RESET}")
            rollback_triggered = True
            break

    separator("═")
    print(f"{BOLD}  Simulation Complete{RESET}")
    separator("═")
    print()

    if rollback_triggered:
        print(f"  {BOLD}Result         :{RESET} {RED}PIPELINE HALTED WITH ROLLBACK{RESET}")
        print(f"  {BOLD}Stages passed  :{RESET} {len(completed_stages)} of {len(CHECKPOINTS)}")
        print()
        for stage in completed_stages:
            print(f"  {GREEN}✔  {stage}{RESET}")
        failed = CHECKPOINTS[len(completed_stages)]
        print(f"  {RED}✘  {failed['name']}{RESET}")
        remaining = CHECKPOINTS[len(completed_stages) + 1:]
        for r in remaining:
            print(f"  {YELLOW}○  {r['name']}  (not reached){RESET}")
    else:
        print(f"  {BOLD}Result         :{RESET} {GREEN}ALL CHECKPOINTS PASSED — DEPLOYMENT AUTHORIZED{RESET}")
        print(f"  {BOLD}Stages passed  :{RESET} {len(completed_stages)} of {len(CHECKPOINTS)}")
        for stage in completed_stages:
            print(f"  {GREEN}✔  {stage}{RESET}")

    print()
    separator("═")
    print()
    print(f"  {BOLD}EXAM KEY CONCEPTS demonstrated in this simulation:{RESET}")
    print()
    print(f"  1. {BOLD}Lifecycle gating{RESET}        — each phase blocks the next until approved")
    print(f"  2. {BOLD}TEVV as a security gate{RESET} — validation failure prevents deployment")
    print(f"  3. {BOLD}Automatic rollback{RESET}      — unsafe pipeline halts without human trigger")
    print(f"  4. {BOLD}Human-in-the-Loop{RESET}       — Stage 4 requires named human approver")
    print(f"  5. {BOLD}Governance accountability{RESET}— every stage has a documented approver")
    print()

    # ── EXERCISE PROMPT ──────────────────────────────────────────────────
    print(f"  {BOLD}{CYAN}TRY IT YOURSELF:{RESET}")
    print(f"  Open this file and set CHECKPOINTS[2]['passed'] = True")
    print(f"  Re-run the script. All four stages should now pass.")
    print(f"  Then set CHECKPOINTS[0]['passed'] = False — what happens?")
    print()
    separator("═")

if __name__ == "__main__":
    try:
        run_simulation()
    except KeyboardInterrupt:
        print("\n\n  Simulation interrupted.")
        sys.exit(0)
