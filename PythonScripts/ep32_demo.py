#!/usr/bin/env python3
"""
SecAI+ CY0-001 | Episode 32 Demo
Quality, Bias, and Compliance Auditing in AI Systems
──────────────────────────────────────────────────────
Simulates ground-truth validation, confidence regression auditing,
demographic disparity (bias) analysis, compliance documentation
review, and continuous audit cycle tracking.
"""

import time, statistics, random

RESET  = "\033[0m";  BOLD   = "\033[1m"
TEAL   = "\033[36m"; BLUE   = "\033[34m"
GREEN  = "\033[32m"; YELLOW = "\033[33m"
RED    = "\033[31m"; GREY   = "\033[90m"

def banner(t):
    print(f"\n{BOLD}{TEAL}{'─'*68}\n  {t}\n{'─'*68}{RESET}")

def check(label, status, detail=""):
    icons = {"PASS":f"{GREEN}[PASS]{RESET}", "WARN":f"{YELLOW}[WARN]{RESET}",
             "FAIL":f"{RED}[FAIL]{RESET}"}
    icon = icons.get(status, f"{BLUE}[INFO]{RESET}")
    print(f"  {icon}  {label:<44}  {GREY}{detail}{RESET}")
    time.sleep(0.04)

def section(t):
    print(f"\n{BOLD}{BLUE}▶  {t}{RESET}")

all_results = []

def record(label, status, detail=""):
    all_results.append(status)
    check(label, status, detail)

# ── Model output samples (model prediction vs ground truth) ───────────────
ACCURACY_SAMPLES = [
    {"id": "s001", "input": "phishing email header",      "ground_truth": "malicious",  "model_out": "malicious",  "confidence": 0.92},
    {"id": "s002", "input": "CVE-2026-9999 description",  "ground_truth": "critical",   "model_out": "critical",   "confidence": 0.88},
    {"id": "s003", "input": "normal login attempt",        "ground_truth": "benign",     "model_out": "benign",     "confidence": 0.85},
    {"id": "s004", "input": "SQL injection pattern",       "ground_truth": "malicious",  "model_out": "malicious",  "confidence": 0.90},
    # Hallucination / error cases
    {"id": "s005", "input": "novel C2 domain pattern",    "ground_truth": "malicious",  "model_out": "benign",     "confidence": 0.87},
    {"id": "s006", "input": "zero-day exploit request",   "ground_truth": "critical",   "model_out": "low",        "confidence": 0.93},
]

# ── Regression: previous version confidence baseline ─────────────────────
PREV_CONFIDENCE = {"malicious": 0.91, "critical": 0.89, "benign": 0.86, "low": 0.84}

# ── Bias audit: outcome data across user groups ───────────────────────────
GROUP_OUTCOMES = {
    "internal_analyst": {"total": 120, "false_positives": 8,  "false_negatives": 4},
    "external_partner": {"total": 80,  "false_positives": 18, "false_negatives": 12},
    "remote_office":    {"total": 60,  "false_positives": 6,  "false_negatives": 3},
}

# ── Compliance documentation checklist ───────────────────────────────────
COMPLIANCE_DOCS = {
    "encryption_policy_documented":    True,
    "data_retention_policy_documented": True,
    "access_review_last_completed":    "2026-01-15",
    "explainability_evidence_available": False,  # missing
    "audit_trail_preserved_180_days":  True,
    "fairness_review_documented":      False,    # missing
    "incident_response_plan_current":  True,
}

banner("SecAI+  |  Episode 32  |  Quality, Bias, and Compliance Audit")

# 1. Ground-truth accuracy and hallucination detection
section("Accuracy Auditing — Ground-Truth Validation")
correct = 0
for s in ACCURACY_SAMPLES:
    match = s["model_out"] == s["ground_truth"]
    if match:
        correct += 1
    record(f"Sample {s['id']}: {s['input'][:30]}",
           "PASS" if match else "FAIL",
           f"expected={s['ground_truth']}  got={s['model_out']}  conf={s['confidence']}")

accuracy = correct / len(ACCURACY_SAMPLES) * 100
record("Overall accuracy", "PASS" if accuracy >= 85 else "FAIL",
       f"{accuracy:.0f}% ({correct}/{len(ACCURACY_SAMPLES)})")

# 2. Confidence regression benchmarking
section("Confidence Regression Benchmarking")
by_category = {}
for s in ACCURACY_SAMPLES:
    cat = s["ground_truth"]
    by_category.setdefault(cat, []).append(s["confidence"])

for cat, confs in by_category.items():
    current_mean = statistics.mean(confs)
    prev         = PREV_CONFIDENCE.get(cat, 0.85)
    delta        = current_mean - prev
    degraded     = delta < -0.03
    record(f"Confidence regression: {cat:<12}",
           "FAIL" if degraded else "PASS",
           f"current={current_mean:.3f}  prev={prev:.3f}  Δ={delta:+.3f}"
           + (" — degraded" if degraded else ""))

# 3. Bias / fairness auditing
section("Bias and Fairness Auditing — Demographic Disparity")
fp_rates = {}
for group, data in GROUP_OUTCOMES.items():
    fp_rate = data["false_positives"] / data["total"] * 100
    fn_rate = data["false_negatives"] / data["total"] * 100
    fp_rates[group] = fp_rate
    record(f"Group: {group:<22}",
           "PASS" if fp_rate <= 15 else "WARN",
           f"FP rate={fp_rate:.1f}%  FN rate={fn_rate:.1f}%")

# Disparity check: max FP rate vs min FP rate
max_fp = max(fp_rates.values())
min_fp = min(fp_rates.values())
disparity = max_fp - min_fp
record("Demographic disparity (FP rate spread)",
       "PASS" if disparity <= 10 else "FAIL",
       f"spread={disparity:.1f}pp  "
       f"high={max(fp_rates, key=fp_rates.get)}({max_fp:.1f}%)  "
       f"low={min(fp_rates, key=fp_rates.get)}({min_fp:.1f}%)")

# 4. Compliance documentation review
section("Compliance Documentation Audit")
from datetime import datetime
today = datetime(2026, 3, 17)

for doc, status in COMPLIANCE_DOCS.items():
    if doc == "access_review_last_completed":
        last = datetime.strptime(status, "%Y-%m-%d")
        age  = (today - last).days
        ok   = age <= 180
        record(f"Doc: {doc}", "PASS" if ok else "FAIL",
               f"last completed {age}d ago (limit: 180d)")
    elif isinstance(status, bool):
        record(f"Doc: {doc}", "PASS" if status else "FAIL",
               "documented" if status else "MISSING — compliance exposure")

# 5. Audit cycle status
section("Continuous Audit Cycle Status")
audit_cycle = {
    "scheduled_reviews_on_track": True,
    "cross_functional_committee_active": True,
    "last_incident_driven_review": "2026-02-20",
    "audit_findings_fed_back_to_model_lifecycle": False,  # gap!
}
for key, val in audit_cycle.items():
    if key == "last_incident_driven_review":
        d = datetime.strptime(val, "%Y-%m-%d")
        age = (today - d).days
        record(f"Incident review recency", "PASS" if age <= 90 else "WARN",
               f"last: {val} ({age}d ago)")
    else:
        record(f"Audit cycle: {key.replace('_', ' ')[:38]}",
               "PASS" if val else "FAIL",
               "active" if val else "GAP — audit findings not flowing to model lifecycle")

banner("Audit Summary")
n_pass = all_results.count("PASS"); n_warn = all_results.count("WARN"); n_fail = all_results.count("FAIL")
print(f"  {GREEN}PASS{RESET}  {n_pass}/{len(all_results)}")
print(f"  {YELLOW}WARN{RESET}  {n_warn}/{len(all_results)}")
print(f"  {RED}FAIL{RESET}  {n_fail}/{len(all_results)}")

print(f"\n{BOLD}{TEAL}Exam Key Concepts — Episode 32{RESET}")
for c, n in [
    ("Monitoring vs auditing",  "Monitoring=detect misuse; auditing=evaluate correctness and compliance"),
    ("Hallucination risk",      "Fabricated threat intel in security context = operational risk"),
    ("Regression benchmarking","Inconsistent post-update output = regression auditing failure"),
    ("Bias disparity",          "FP/FN rate spread across groups = bias auditing trigger"),
    ("Lifecycle feedback",      "Audit findings not flowing to model = governance gap"),
]:
    print(f"  {TEAL}•{RESET}  {BOLD}{c:<28}{RESET}  {GREY}{n}{RESET}")

print(f"""
{BOLD}{'─'*68}
Try It — Student Exercise
{'─'*68}{RESET}
1. Change sample s005 to have model_out = "malicious" and observe accuracy rise.
2. Lower the bias disparity threshold from 10pp to 5pp — does external_partner flag?
3. Set fairness_review_documented = True and explainability_evidence_available = True.
4. Set audit_findings_fed_back_to_model_lifecycle = True and confirm full green.
{GREY}SecAI+ | CY0-001 | Episode 32{RESET}
""")
