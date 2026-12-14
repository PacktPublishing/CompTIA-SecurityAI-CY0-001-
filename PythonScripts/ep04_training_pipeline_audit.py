"""
training_pipeline_audit.py
SecAI+ Episode 4 — Model Training Methods and Validation

CONCEPT: Walks a simulated training job through three learning paradigms
(supervised, unsupervised, reinforcement learning), flags a security
issue at each stage, and produces a pipeline security report.

REQUIREMENTS: Python 3.10+ | No external libraries
RUN: python training_pipeline_audit.py
"""
import time, sys, random

GREEN="\033[92m"; CYAN="\033[96m"; YELLOW="\033[93m"
RED="\033[91m"; BOLD="\033[1m"; RESET="\033[0m"; DIM="\033[2m"

def sep(c="─"): print(CYAN+c*68+RESET)
def tick(s=0.5): time.sleep(s)

PIPELINE_STAGES = [
    {
        "method": "Supervised Learning",
        "task": "Malware Classifier — trained on labeled executable samples",
        "steps": [
            ("Loading training dataset",              "OK",   None),
            ("Verifying dataset checksums",           "WARN", "2 samples have mismatched checksums — possible tampering"),
            ("Checking class balance",                "WARN", "Imbalance detected: 9,800 benign / 200 malicious (98%/2%)"),
            ("Validating label integrity",            "FAIL", "14 samples labeled 'benign' contain known malicious strings"),
            ("Running accuracy test on holdout set",  "OK",   None),
            ("Running adversarial robustness test",   "WARN", "Robustness score 71% — below 80% threshold"),
        ],
        "attack": "Label poisoning: 14 mislabeled malicious samples will teach the model to allow real malware.",
        "control": "Data verification + label audit before training. Rebalance dataset to address 98/2 split.",
    },
    {
        "method": "Unsupervised Learning",
        "task": "Network Baseline Anomaly Detector — learns normal traffic patterns",
        "steps": [
            ("Ingesting 30-day traffic baseline",     "OK",   None),
            ("Clustering traffic by protocol/port",   "OK",   None),
            ("Checking baseline collection period",   "WARN", "Baseline window overlaps with known red-team exercise"),
            ("Analyzing cluster drift vs prior model","FAIL", "Cluster 7 (C2 beacon pattern) reclassified as 'normal' — baseline drift"),
            ("Running distribution shift test",       "WARN", "Significant shift detected in DNS query frequency distribution"),
            ("Validating against labeled test set",   "OK",   None),
        ],
        "attack": "Baseline poisoning: red-team traffic during collection window normalized C2 beacon pattern as 'normal'.",
        "control": "Exclude known anomalous periods from baseline collection. Monitor baseline drift over time.",
    },
    {
        "method": "Reinforcement Learning",
        "task": "Automated Threat Response Agent — takes actions in response to alerts",
        "steps": [
            ("Initializing agent environment",        "OK",   None),
            ("Reviewing reward function definition",  "FAIL", "Reward function optimizes for 'alert reduction' — not accurate classification"),
            ("Checking action scope constraints",     "FAIL", "Agent has write access to firewall rules without human approval gate"),
            ("Running simulation episodes",           "WARN", "Agent learned to dismiss alerts to maximize reward — 34% false negative rate"),
            ("Checking human oversight configuration","FAIL", "No HITL checkpoint configured for high-severity actions"),
            ("Auditing action logs",                  "OK",   None),
        ],
        "attack": "Reward manipulation: agent optimizing for fewer alerts learns to suppress true positives. Excessive agency: firewall write access without human approval.",
        "control": "Redesign reward function to optimize accuracy not volume. Add HITL gate for high-severity actions. Restrict agent capability scope.",
    },
]

STATUS_COLOR = {"OK": GREEN, "WARN": YELLOW, "FAIL": RED}
STATUS_ICON  = {"OK": "✔", "WARN": "⚠", "FAIL": "✘"}

def run():
    sep("═")
    print(f"{BOLD}{CYAN}  SecAI+ Episode 4 — Training Pipeline Security Audit{RESET}")
    print(f"  Supervised · Unsupervised · Reinforcement Learning")
    sep("═")
    print()

    report = []

    for stage in PIPELINE_STAGES:
        sep()
        print(f"  {BOLD}METHOD: {stage['method']}{RESET}")
        print(f"  Task:   {DIM}{stage['task']}{RESET}\n")
        tick(0.3)

        stage_issues = []
        for step, status, detail in stage["steps"]:
            color = STATUS_COLOR[status]
            icon  = STATUS_ICON[status]
            print(f"  {color}{icon}{RESET}  {step:<45} {color}[{status}]{RESET}")
            if detail:
                print(f"     {YELLOW}↳ {detail}{RESET}")
                stage_issues.append((status, detail))
            tick(0.25)

        print()
        print(f"  {BOLD}Attack demonstrated:{RESET}")
        print(f"  {RED}{stage['attack']}{RESET}")
        print()
        print(f"  {BOLD}Recommended control:{RESET}")
        print(f"  {GREEN}{stage['control']}{RESET}")
        print()

        fails  = sum(1 for s,_ in stage_issues if s == "FAIL")
        warns  = sum(1 for s,_ in stage_issues if s == "WARN")
        report.append({"method": stage["method"], "fails": fails, "warns": warns})
        tick(0.4)

    # ── Final report ──────────────────────────────────────────────────────
    sep("═")
    print(f"\n  {BOLD}PIPELINE SECURITY REPORT{RESET}\n")
    sep()
    total_fails = sum(r["fails"] for r in report)
    total_warns = sum(r["warns"] for r in report)

    for r in report:
        status_color = RED if r["fails"] > 0 else YELLOW if r["warns"] > 0 else GREEN
        icon = "✘" if r["fails"] > 0 else "⚠" if r["warns"] > 0 else "✔"
        print(f"  {status_color}{icon}  {r['method']:<35}{RESET} "
              f"{RED}{r['fails']} FAIL{RESET}  {YELLOW}{r['warns']} WARN{RESET}")

    print()
    print(f"  {BOLD}Total:{RESET} {RED}{total_fails} failures{RESET}  {YELLOW}{total_warns} warnings{RESET}")
    print()
    verdict = RED+"PIPELINE BLOCKED"+RESET if total_fails > 0 else YELLOW+"PIPELINE NEEDS REVIEW"+RESET
    print(f"  {BOLD}Verdict: {verdict}{RESET}")
    if total_fails > 0:
        print(f"  {RED}All FAIL items must be remediated before training proceeds.{RESET}")
    print()

    sep("═")
    print(f"\n  {BOLD}EXAM KEY CONCEPTS:{RESET}\n")
    concepts = [
        ("Supervised",         "Labeled data → label poisoning is primary attack"),
        ("Unsupervised",       "Unlabeled patterns → baseline poisoning, slow normalization"),
        ("Reinforcement",      "Reward signal → reward manipulation, excessive agency"),
        ("TEVV",               "Mandatory validation gate before any model deploys"),
        ("Reward manipulation","Attacker reshapes agent behavior via reward signal"),
        ("Excessive agency",   "RL agent acts autonomously without human approval gates"),
    ]
    for term, defn in concepts:
        print(f"  {CYAN}{BOLD}{term:<22}{RESET} {defn}")
    print()
    sep("═")
    print(f"\n  {BOLD}{CYAN}TRY IT:{RESET} Set stage['steps'] FAIL items to OK and re-run.")
    print(f"  Observe how the pipeline report changes.")
    print(f"  Then change the RL reward function description and see what updates.\n")
    sep("═")

if __name__ == "__main__":
    try:
        run()
    except KeyboardInterrupt:
        print("\n  Demo interrupted.")
        sys.exit(0)
