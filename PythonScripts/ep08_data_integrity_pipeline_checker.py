"""
data_integrity_pipeline_checker.py
SecAI+ Episode 8 — AI Data Processing and Integrity Controls

CONCEPT: Runs a simulated training dataset through 7 data processing
checks. Each check either passes or flags a specific issue with
remediation guidance. Produces a final trust score.

REQUIREMENTS: Python 3.10+ | No external libraries
RUN: python data_integrity_pipeline_checker.py
"""
import hashlib, time, sys, random

GREEN="\033[92m"; CYAN="\033[96m"; YELLOW="\033[93m"
RED="\033[91m"; BOLD="\033[1m"; RESET="\033[0m"; DIM="\033[2m"

def sep(c="─"): print(CYAN+c*68+RESET)

# Simulated dataset metadata
DATASET = {
    "name":           "SecAI_Malware_Training_v3.csv",
    "total_records":  12_847,
    "class_counts":   {"MALICIOUS": 487, "BENIGN": 12_360},
    "collected_hash": "a3f8c2d1e9b4071f",
    "current_hash":   "a3f8c2d1e9b4071f",   # matches → integrity OK
    "source":         "Internal SOC telemetry + VirusTotal API",
    "provenance_doc": True,
    "null_fields":    234,
    "duplicate_rows": 19,
    "invalid_labels": 7,
    "augmentation_bias_detected": True,
    "lineage_gaps":   2,
}

CHECKS = [
    {
        "name":       "1. Data Cleansing",
        "desc":       "Remove null values, duplicates, malformed records",
        "control":    "Data cleansing",
        "run": lambda d: (
            "FAIL" if (d["null_fields"] > 100 or d["duplicate_rows"] > 10 or d["invalid_labels"] > 0)
            else "PASS",
            f"{d['null_fields']} null fields, {d['duplicate_rows']} duplicates, {d['invalid_labels']} invalid labels found",
            "Remove null records, deduplicate, remediate invalid labels before training"
        ),
    },
    {
        "name":       "2. Data Verification",
        "desc":       "Confirm records are authentic and accurately labeled",
        "control":    "Data verification",
        "run": lambda d: (
            "FAIL" if d["invalid_labels"] > 0 else "PASS",
            f"{d['invalid_labels']} records with labels inconsistent with content" if d["invalid_labels"] > 0 else "All labels verified against content",
            "Cross-reference labels against known-good reference dataset; remove or relabel inconsistent samples"
        ),
    },
    {
        "name":       "3. Data Lineage",
        "desc":       "Verify complete audit trail from source to training pipeline",
        "control":    "Data lineage",
        "run": lambda d: (
            "WARN" if d["lineage_gaps"] > 0 else "PASS",
            f"{d['lineage_gaps']} gaps in lineage documentation — {d['lineage_gaps']} transformation steps undocumented",
            "Document all ETL transformations. Any undocumented step is a potential supply chain attack insertion point"
        ),
    },
    {
        "name":       "4. Data Integrity",
        "desc":       "Verify dataset hash matches hash at time of collection",
        "control":    "Data integrity",
        "run": lambda d: (
            "PASS" if d["collected_hash"] == d["current_hash"] else "FAIL",
            f"Collected hash: {d['collected_hash']} | Current hash: {d['current_hash']}",
            "Hash mismatch indicates unauthorized modification — investigate before proceeding"
        ),
    },
    {
        "name":       "5. Data Provenance",
        "desc":       "Confirm data origin is documented and trustworthy",
        "control":    "Data provenance",
        "run": lambda d: (
            "PASS" if d["provenance_doc"] else "FAIL",
            f"Source: {d['source']} | Provenance document: {'Present' if d['provenance_doc'] else 'MISSING'}",
            "All training data must have documented origin with licensing and collection authorization"
        ),
    },
    {
        "name":       "6. Data Augmentation Review",
        "desc":       "Validate augmented samples don't introduce systematic bias",
        "control":    "Data augmentation",
        "run": lambda d: (
            "WARN" if d["augmentation_bias_detected"] else "PASS",
            "Augmented samples skewed toward benign class — may amplify existing imbalance",
            "Review augmentation strategy; ensure augmented samples maintain class distribution"
        ),
    },
    {
        "name":       "7. Data Balancing",
        "desc":       "Check class distribution for training bias",
        "control":    "Data balancing",
        "run": lambda d: {
            "ratio": d["class_counts"]["MALICIOUS"] / d["total_records"],
        } and (
            "FAIL" if (d["class_counts"]["MALICIOUS"] / d["total_records"]) < 0.05 else "WARN"
            if (d["class_counts"]["MALICIOUS"] / d["total_records"]) < 0.15 else "PASS",
            f"MALICIOUS: {d['class_counts']['MALICIOUS']:,} ({d['class_counts']['MALICIOUS']/d['total_records']:.1%}) | "
            f"BENIGN: {d['class_counts']['BENIGN']:,} ({d['class_counts']['BENIGN']/d['total_records']:.1%})",
            "Severe imbalance detected. Apply oversampling (SMOTE), undersampling, or class weighting before training"
        ),
    },
]

STATUS_COLOR = {"PASS": GREEN, "WARN": YELLOW, "FAIL": RED}
STATUS_ICON  = {"PASS": "✔", "WARN": "⚠", "FAIL": "✘"}
STATUS_WEIGHT = {"PASS": 0, "WARN": 5, "FAIL": 20}

def run():
    sep("═")
    print(f"{BOLD}{CYAN}  SecAI+ Episode 8 — Data Integrity Pipeline Checker{RESET}")
    print(f"  Running 7 data processing checks on: {DATASET['name']}")
    sep("═")
    print(f"\n  Records: {DATASET['total_records']:,}   "
          f"Malicious: {DATASET['class_counts']['MALICIOUS']:,}   "
          f"Benign: {DATASET['class_counts']['BENIGN']:,}\n")

    check_results = []
    for check in CHECKS:
        sep()
        print(f"  {BOLD}{check['name']}{RESET}")
        print(f"  {DIM}Control: {check['control']}{RESET}")
        time.sleep(0.5)

        status, detail, remediation = check["run"](DATASET)
        color = STATUS_COLOR[status]
        icon  = STATUS_ICON[status]

        print(f"\n  {color}{icon}  Status: {status}{RESET}")
        print(f"  Finding:    {detail}")
        if status != "PASS":
            print(f"  Remediate:  {YELLOW}{remediation}{RESET}")
        print()
        check_results.append((check["name"], status, check["control"]))
        time.sleep(0.2)

    # Trust score
    sep("═")
    penalty = sum(STATUS_WEIGHT[s] for _, s, _ in check_results)
    trust_score = max(0, 100 - penalty)

    fails = sum(1 for _, s, _ in check_results if s == "FAIL")
    warns = sum(1 for _, s, _ in check_results if s == "WARN")
    passes = sum(1 for _, s, _ in check_results if s == "PASS")

    score_color = GREEN if trust_score >= 80 else YELLOW if trust_score >= 60 else RED
    bar_filled = int(trust_score / 5)
    trust_bar = f"{score_color}{'█'*bar_filled}{'░'*(20-bar_filled)}{RESET}"

    print(f"\n  {BOLD}DATA TRUST SCORE:{RESET} {trust_bar} {score_color}{trust_score}/100{RESET}")
    print(f"  Checks: {GREEN}{passes} PASS{RESET}  {YELLOW}{warns} WARN{RESET}  {RED}{fails} FAIL{RESET}\n")

    if trust_score < 60:
        print(f"  {RED}{BOLD}RESULT: Dataset NOT cleared for training.{RESET}")
        print(f"  {RED}Remediate all FAIL items and re-run this check before proceeding.{RESET}")
    elif trust_score < 80:
        print(f"  {YELLOW}{BOLD}RESULT: Dataset cleared with conditions.{RESET}")
        print(f"  {YELLOW}Address WARN items before training to reduce downstream risk.{RESET}")
    else:
        print(f"  {GREEN}{BOLD}RESULT: Dataset cleared for training.{RESET}")
    print()

    sep("═")
    print(f"\n  {BOLD}CONTROL → SECURITY OUTCOME MAPPING:{RESET}\n")
    mappings = [
        ("Data cleansing",     "Removes injected/malformed samples before they influence training"),
        ("Data verification",  "Catches mislabeled records — prevents model from learning wrong patterns"),
        ("Data lineage",       "Audit trail for supply chain attack investigation"),
        ("Data integrity",     "Detects unauthorized modification of dataset in transit or at rest"),
        ("Data provenance",    "Confirms legitimate origin — blocks unauthorized training data"),
        ("Data augmentation",  "Review ensures synthetic samples don't amplify bias"),
        ("Data balancing",     "Prevents systematic false-negative bias in security classifiers"),
    ]
    for ctrl, outcome in mappings:
        print(f"  {CYAN}{BOLD}{ctrl:<22}{RESET} {outcome}")
    print()
    sep("═")
    print(f"\n  {BOLD}{CYAN}TRY IT:{RESET} Set DATASET['current_hash'] to a different value.")
    print(f"  Re-run and observe the integrity check fail — then investigate why a")
    print(f"  hash mismatch is treated as a security incident, not just a data error.\n")
    sep("═")

if __name__ == "__main__":
    try:
        run()
    except KeyboardInterrupt:
        print("\n  Demo interrupted.")
        sys.exit(0)
