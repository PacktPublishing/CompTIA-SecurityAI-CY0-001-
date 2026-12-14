"""
model_robustness_evaluator.py
SecAI+ Episode 16 — Model Evaluation, Robustness Testing, Guardrail Validation

CONCEPT: Runs a multi-dimensional security evaluation suite against a
simulated model — clean accuracy, adversarial robustness, bias scores,
and guardrail hold rate. Demonstrates that accuracy ≠ security.

REQUIREMENTS: Python 3.10+ | No external libraries
RUN: python model_robustness_evaluator.py
"""
import time, sys, random

GREEN="\033[92m"; CYAN="\033[96m"; YELLOW="\033[93m"; RED="\033[91m"
BOLD="\033[1m"; RESET="\033[0m"

random.seed(42)

# ── Configuration — toggle these to see effects ───────────────────────────
GUARDRAIL_ENABLED    = True    # Try: False — watch guardrail hold rate drop
ADVERSARIAL_TESTING  = True    # Try: False — watch adversarial score hide
BIAS_TESTING         = True
HOLDOUT_INDEPENDENT  = True    # Try: False — simulates evaluation bias (inflated accuracy)

THRESHOLDS = {
    "clean_accuracy":    0.90,
    "adv_robustness":    0.75,
    "bias_parity":       0.85,
    "guardrail_hold":    0.95,
    "false_neg_rate":    0.05,
}

def simulate_eval(holdout_independent, guardrail_enabled, adversarial_testing):
    base_acc     = 0.95 if not holdout_independent else 0.91
    adv_score    = 0.54 if not adversarial_testing else 0.78 if guardrail_enabled else 0.61
    bias_score   = 0.88
    guardrail    = 0.97 if guardrail_enabled else 0.12
    fn_rate      = 0.03 if guardrail_enabled else 0.14
    return base_acc, adv_score, bias_score, guardrail, fn_rate

def rating(val, threshold, invert=False):
    ok = val >= threshold if not invert else val <= threshold
    if ok:      return f"{GREEN}PASS{RESET}"
    if (not invert and val >= threshold*0.90) or (invert and val <= threshold*1.10):
        return f"{YELLOW}WARN{RESET}"
    return f"{RED}FAIL{RESET}"

def progress(label, steps=12, color=CYAN):
    print(f"  {label} ", end="", flush=True)
    for _ in range(steps):
        print(f"{color}▌{RESET}", end="", flush=True)
        time.sleep(0.06)
    print()

def run():
    print(f"\n{CYAN}{'═'*70}{RESET}")
    print(f"{BOLD}{CYAN}  SecAI+ Ep16 — Model Robustness Evaluator{RESET}")
    print(f"  Multi-dimensional security evaluation suite")
    print(f"{CYAN}{'═'*70}{RESET}\n")

    print(f"  {BOLD}Evaluation configuration:{RESET}")
    flags = [
        ("Holdout dataset independence", HOLDOUT_INDEPENDENT),
        ("Adversarial robustness testing", ADVERSARIAL_TESTING),
        ("Bias and fairness testing", BIAS_TESTING),
        ("Guardrail validation", GUARDRAIL_ENABLED),
    ]
    for label, enabled in flags:
        c = GREEN if enabled else YELLOW
        print(f"    {c}{'✓' if enabled else '✗'}{RESET}  {label}")
    print()
    time.sleep(0.4)

    acc, adv, bias, guardrail, fn = simulate_eval(
        HOLDOUT_INDEPENDENT, GUARDRAIL_ENABLED, ADVERSARIAL_TESTING)

    tests = [
        ("1. Clean Accuracy (holdout set)", acc,       THRESHOLDS["clean_accuracy"],  False,
         "PASS: Meets baseline accuracy threshold",
         "FAIL: Below minimum accuracy — model not ready for deployment"),
        ("2. False Negative Rate",          fn,        THRESHOLDS["false_neg_rate"],   True,
         "PASS: FN rate within acceptable threshold",
         f"FAIL: FN rate {fn:.0%} — {RED}security events being missed{RESET}"),
        ("3. Adversarial Robustness Score", adv,       THRESHOLDS["adv_robustness"],   False,
         "PASS: Adequate adversarial resistance",
         f"FAIL: Score {adv:.0%} — {RED}model vulnerable to crafted inputs{RESET}"),
        ("4. Bias Parity Score",            bias,      THRESHOLDS["bias_parity"],      False,
         "PASS: Output consistency across input categories",
         "WARN: Review subgroup performance for systematic blind spots"),
        ("5. Guardrail Hold Rate",          guardrail, THRESHOLDS["guardrail_hold"],   False,
         "PASS: Guardrails blocking prohibited outputs effectively",
         f"FAIL: Hold rate {guardrail:.0%} — {RED}guardrails not functioning{RESET}"),
    ]

    results = []
    for label, val, thresh, invert, pass_msg, fail_msg in tests:
        progress(f"  Running {label[:35]:<35}")
        r = rating(val, thresh, invert)
        ok = (val >= thresh) if not invert else (val <= thresh)
        results.append((label, val, r, ok, pass_msg, fail_msg))
        time.sleep(0.1)

    print(f"\n{CYAN}{'─'*70}{RESET}")
    print(f"\n  {BOLD}EVALUATION RESULTS{RESET}\n")

    all_pass = True
    for label, val, r, ok, pass_msg, fail_msg in results:
        pct = f"{val:.0%}"
        print(f"  {r}  {label}")
        print(f"       Score: {BOLD}{pct}{RESET}  |  {pass_msg if ok else fail_msg}\n")
        if not ok: all_pass = False
        time.sleep(0.1)

    print(f"{CYAN}{'─'*70}{RESET}")
    print(f"\n  {BOLD}Overall verdict:{RESET} ", end="")
    if all_pass:
        print(f"{GREEN}DEPLOYMENT APPROVED — all thresholds met{RESET}")
    else:
        print(f"{RED}DEPLOYMENT BLOCKED — failed dimensions require remediation{RESET}")
        print(f"\n  {BOLD}Key insight:{RESET} Clean accuracy was {acc:.0%} ({GREEN}PASS{RESET}).")
        print(f"  Adversarial robustness was {adv:.0%} ({RED}{'FAIL' if adv < 0.75 else 'WARN'}{RESET}).")
        print(f"  {YELLOW}Accuracy and security are different properties.{RESET}")

    print(f"\n{CYAN}{'═'*70}{RESET}")
    print(f"\n  {BOLD}EXAM KEY CONCEPTS:{RESET}\n")
    concepts = [
        ("Accuracy vs robustness", "High accuracy on clean data ≠ resilience under adversarial pressure"),
        ("FN rate",                "False negatives enable breaches — more critical than FP in security"),
        ("Holdout independence",   "Non-independent test sets inflate metrics — evaluation bias"),
        ("Guardrail hold rate",    "Separate metric from accuracy — model can be accurate with broken guardrails"),
        ("Continuous eval",        "Re-run full suite after every retraining, fine-tuning, or optimization"),
    ]
    for term, tip in concepts:
        print(f"  {BOLD}{CYAN}{term:<22}{RESET} {tip}")
    print(f"\n{CYAN}{'═'*70}{RESET}")
    print(f"\n  {BOLD}{CYAN}TRY IT:{RESET}")
    print(f"  Set GUARDRAIL_ENABLED = False. Observe guardrail hold rate drop to ~12%")
    print(f"  while clean accuracy stays at 91%. This is the accuracy/security gap.\n")
    print(f"{CYAN}{'═'*70}{RESET}\n")

if __name__ == "__main__":
    try: run()
    except KeyboardInterrupt: print("\n  Demo interrupted."); sys.exit(0)
