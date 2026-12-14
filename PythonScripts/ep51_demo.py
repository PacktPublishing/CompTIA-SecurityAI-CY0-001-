#!/usr/bin/env python3
"""
SecAI+ CY0-001 | Episode 51 Demo
Responsible AI Principles
──────────────────────────
Evaluates an AI system against all five Responsible AI principles:
fairness (demographic parity + equal opportunity), transparency,
privacy (three AI-specific risks), explainability (SHAP/LIME),
and accountability. Produces a compliance scorecard.
"""

import time, statistics

RESET  = "\033[0m";  BOLD   = "\033[1m"
TEAL   = "\033[36m"; BLUE   = "\033[34m"
GREEN  = "\033[32m"; YELLOW = "\033[33m"
RED    = "\033[31m"; GREY   = "\033[90m"

def banner(t):
    print(f"\n{BOLD}{TEAL}{'─'*66}\n  {t}\n{'─'*66}{RESET}")

def check(label, status, detail=""):
    icons = {"PASS":f"{GREEN}[PASS]{RESET}", "FAIL":f"{RED}[FAIL]{RESET}",
             "WARN":f"{YELLOW}[WARN]{RESET}", "INFO":f"{BLUE}[INFO]{RESET}"}
    icon = icons.get(status, icons["INFO"])
    print(f"  {icon}  {label:<44}  {GREY}{detail}{RESET}")
    time.sleep(0.04)

def section(t):
    print(f"\n{BOLD}{BLUE}▶  {t}{RESET}")

banner("SecAI+  |  Episode 51  |  Responsible AI Principles Evaluator")

all_results = []

def record(label, status, detail=""):
    all_results.append(status)
    check(label, status, detail)

# ─── AI System Under Evaluation ───────────────────────────────────────────
SYSTEM = {
    "name": "ThreatScore AI — Insider Threat Detection Model",
    "type": "classification",
    "deployment": "high-stakes automated decision support",
}
print(f"  System: {BOLD}{SYSTEM['name']}{RESET}")
print(f"  Type: {SYSTEM['type']}  |  Use: {SYSTEM['deployment']}\n")

# ─── 1. Fairness ──────────────────────────────────────────────────────────
section("Principle 1 — Fairness")

# Outcome rates by department group
GROUP_OUTCOMES = {
    "engineering":  {"total": 500, "flagged": 48,  "actual_threats": 45},
    "finance":      {"total": 300, "flagged": 62,  "actual_threats": 28},  # high FP rate
    "operations":   {"total": 400, "flagged": 38,  "actual_threats": 35},
    "hr":           {"total": 200, "flagged": 44,  "actual_threats": 18},  # high FP rate
}

flag_rates = {}
fpr_rates  = {}
for group, data in GROUP_OUTCOMES.items():
    flag_rate = data["flagged"] / data["total"]
    fp = data["flagged"] - data["actual_threats"]
    fpr = fp / (data["total"] - data["actual_threats"])
    flag_rates[group] = flag_rate
    fpr_rates[group]  = fpr
    print(f"  {group:<14} flag_rate={flag_rate:.1%}  FPR={fpr:.1%}")

max_flag = max(flag_rates.values()); min_flag = min(flag_rates.values())
max_fpr  = max(fpr_rates.values());  min_fpr  = min(fpr_rates.values())
flag_disparity = max_flag - min_flag
fpr_disparity  = max_fpr  - min_fpr

record("Demographic parity (flag rate disparity)",
       "PASS" if flag_disparity <= 0.08 else "FAIL",
       f"spread={flag_disparity:.1%} ({min(flag_rates,key=flag_rates.get)}→{max(flag_rates,key=flag_rates.get)})")
record("Equal opportunity (FPR disparity)",
       "PASS" if fpr_disparity <= 0.05 else "FAIL",
       f"spread={fpr_disparity:.1%} — finance/HR disproportionately flagged")

# ─── 2. Transparency ──────────────────────────────────────────────────────
section("Principle 2 — Transparency")

TRANSPARENCY_CONTROLS = {
    "Users informed AI is used in threat assessment":     True,
    "Factors considered disclosed to HR/management":       True,
    "Model limitations documented and communicated":       False,  # gap
    "Regulatory disclosure requirements met":              True,
    "Audit trail available for transparency verification": True,
}

for label, ok in TRANSPARENCY_CONTROLS.items():
    record(label[:48], "PASS" if ok else "FAIL",
           "in place" if ok else "GAP — model limitations not communicated to users")

# ─── 3. Privacy ───────────────────────────────────────────────────────────
section("Principle 3 — Privacy (Three AI-Specific Risks)")

PRIVACY_CONTROLS = {
    "inference_attack_protection": {
        "ok": False,
        "risk": "Model trained on behavioral data can infer health status from work patterns",
        "control_needed": "Differential privacy or feature removal for sensitive attribute proxies",
    },
    "training_data_memorization": {
        "ok": True,
        "control": "Training data anonymized and minimized before model training",
    },
    "re_identification_protection": {
        "ok": False,
        "risk": "Model applied to 'anonymized' behavioral logs can re-identify individuals",
        "control_needed": "K-anonymity validation before model application to anonymized datasets",
    },
}

for risk_name, details in PRIVACY_CONTROLS.items():
    ok = details["ok"]
    label = risk_name.replace("_", " ").title()
    record(f"Privacy: {label}", "PASS" if ok else "FAIL",
           details.get("control", details.get("risk",""))[:60])

# ─── 4. Explainability ────────────────────────────────────────────────────
section("Principle 4 — Explainability (LIME and SHAP)")

EXPLAINABILITY_STATE = {
    "shap_implemented":          True,
    "lime_available":            False,
    "per_prediction_explanation":True,
    "explanation_user_readable": True,
    "explanation_for_appeals":   True,
    "technical_interpretability":False,  # black-box model — expected, not required
}

print(f"  {GREY}Note: Interpretability (full model transparency) ≠ Explainability (per-decision account){RESET}")
for label, ok in EXPLAINABILITY_STATE.items():
    if label == "technical_interpretability":
        check(f"Technical interpretability (full model)", "INFO",
              "black-box model — explainability sufficient; interpretability not required")
        continue
    record(label.replace("_", " ").title()[:46],
           "PASS" if ok else ("WARN" if "lime" in label else "FAIL"),
           "implemented" if ok else "not implemented")

print(f"\n  {TEAL}SHAP example output:{RESET}")
SHAP_EXAMPLE = {
    "employee_id": "EMP-4422",
    "threat_score": 0.73,
    "shap_values": {
        "data_exfil_volume":     +0.31,
        "after_hours_access":    +0.22,
        "failed_auth_attempts":  +0.18,
        "peer_comparison_score": -0.08,
        "tenure_years":          -0.05,
    }
}
print(f"  Employee {SHAP_EXAMPLE['employee_id']}  threat_score={SHAP_EXAMPLE['threat_score']}")
for feature, contribution in sorted(SHAP_EXAMPLE["shap_values"].items(), key=lambda x: -abs(x[1])):
    col = RED if contribution > 0 else GREEN
    print(f"    {col}{contribution:+.2f}{RESET}  {feature.replace('_',' ')}")

# ─── 5. Accountability ────────────────────────────────────────────────────
section("Principle 5 — Accountability")

ACCOUNTABILITY_CONTROLS = {
    "AI Product Owner identified and documented": True,
    "Incident escalation path defined":           True,
    "Audit trail for all automated decisions":    True,
    "Appeals process for flagged employees":      False,  # gap
    "Periodic accountability review scheduled":   True,
}

for label, ok in ACCOUNTABILITY_CONTROLS.items():
    record(label[:48], "PASS" if ok else "FAIL",
           "in place" if ok else "GAP — employees cannot appeal automated threat flags")

# ─── Scorecard ────────────────────────────────────────────────────────────
banner("Responsible AI Compliance Scorecard")
n_pass = all_results.count("PASS"); n_fail = all_results.count("FAIL"); n_warn = all_results.count("WARN")
print(f"  {GREEN}PASS{RESET} {n_pass}/{len(all_results)}  |  {YELLOW}WARN{RESET} {n_warn}  |  {RED}FAIL{RESET} {n_fail}")

principles = ["Fairness","Transparency","Privacy","Explainability","Accountability"]
p_results  = [all_results[0:2], all_results[2:4], all_results[4:7], all_results[7:10], all_results[10:]]
for p, r in zip(principles, p_results):
    pf = r.count("FAIL"); pw = r.count("WARN")
    col = RED if pf else (YELLOW if pw else GREEN)
    print(f"  {col}{p:<16}{RESET}  {r.count('PASS')}/{len(r)} passing  {'⚠ gaps present' if pf or pw else '✓'}")

print(f"""
{BOLD}{'─'*66}
Try It — Student Exercise
{'─'*66}{RESET}
1. Fix the inference attack risk: add a feature removal step for
   health-proxy behavioral features — rerun to see PASS.
2. Add demographic parity threshold = 0.15 (more lenient) and observe
   if flag_disparity now passes — is this appropriate governance?
3. Add LIME to explainability: set lime_available = True and consider
   when LIME vs SHAP is more appropriate for user explanations.
4. Implement an appeals process: add the accountability control and
   observe the scorecard improvement.
{GREY}SecAI+ | CY0-001 | Episode 51{RESET}
""")
