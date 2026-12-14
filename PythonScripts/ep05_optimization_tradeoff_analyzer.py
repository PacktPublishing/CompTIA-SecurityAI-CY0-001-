"""
optimization_tradeoff_analyzer.py
SecAI+ Episode 5 — Fine-Tuning, Epochs, Pruning, and Quantization

CONCEPT: Simulates a model being progressively optimized — fine-tuned,
then pruned, then quantized. At each step prints accuracy, adversarial
robustness, and model size. Flags when robustness breaches the security
threshold and recommends re-validation.

REQUIREMENTS: Python 3.10+ | No external libraries
RUN: python optimization_tradeoff_analyzer.py
"""
import time, sys

GREEN="\033[92m"; CYAN="\033[96m"; YELLOW="\033[93m"
RED="\033[91m"; BOLD="\033[1m"; RESET="\033[0m"; DIM="\033[2m"

def sep(c="─"): print(CYAN+c*68+RESET)
def bar(val, width=20, good_thresh=80):
    filled = int(val / 100 * width)
    color = GREEN if val >= good_thresh else YELLOW if val >= 60 else RED
    return f"{color}{'█'*filled}{'░'*(width-filled)}{RESET} {val:.1f}%"

OPTIMIZATION_STEPS = [
    {
        "name":        "Base Pre-trained Model",
        "description": "General-purpose LLM, no customization.",
        "accuracy":    78.0,
        "robustness":  85.0,
        "size_mb":     7000,
        "note":        None,
    },
    {
        "name":        "After Fine-Tuning (3 epochs)",
        "description": "Adapted on 50k internal security incident reports.",
        "accuracy":    91.5,
        "robustness":  83.0,
        "size_mb":     7000,
        "note":        "Fine-tuning data is now encoded in weights — model inversion risk elevated. Ensure fine-tuning dataset was classified and redacted before use.",
    },
    {
        "name":        "After Fine-Tuning (12 epochs — overfit)",
        "description": "Extended training on same dataset.",
        "accuracy":    93.1,
        "robustness":  79.5,
        "size_mb":     7000,
        "note":        "Overfitting detected: training accuracy >> validation accuracy. Model may have memorized specific records — extraction risk. Revert to 3-epoch checkpoint.",
    },
    {
        "name":        "After Pruning (40% parameters removed)",
        "description": "Low-weight parameters trimmed for efficiency.",
        "accuracy":    90.8,
        "robustness":  71.2,
        "size_mb":     4200,
        "note":        "Robustness dropped 11.8 points. Adversarial testing required before redeployment. Pruned regions may have handled edge cases and novel variants.",
    },
    {
        "name":        "After Quantization (32-bit → 8-bit)",
        "description": "Reduced numerical precision for edge deployment.",
        "accuracy":    89.5,
        "robustness":  63.4,
        "size_mb":     1050,
        "note":        "⚠ ROBUSTNESS BELOW THRESHOLD (63.4% < 80%). Precision loss degraded adversarial resistance. Model cannot deploy to production without TEVV re-validation.",
    },
    {
        "name":        "After TEVV Re-validation + Robustness Hardening",
        "description": "Adversarial training added post-quantization; re-validated.",
        "accuracy":    88.9,
        "robustness":  81.6,
        "size_mb":     1050,
        "note":        "Robustness restored above threshold. Edge deployment authorized. Size reduction: 85% — viable for on-premises or device deployment.",
    },
]

ROBUSTNESS_THRESHOLD = 80.0

def run():
    sep("═")
    print(f"{BOLD}{CYAN}  SecAI+ Episode 5 — Optimization Tradeoff Analyzer{RESET}")
    print(f"  Fine-Tuning → Pruning → Quantization → Security Impact")
    sep("═")
    print()
    print(f"  {BOLD}Robustness threshold:{RESET} {GREEN}≥ {ROBUSTNESS_THRESHOLD}%{RESET} required for deployment")
    print(f"  {BOLD}Metric:{RESET} Accuracy on standard test set vs adversarial robustness score\n")

    prev_robust = None
    for step in OPTIMIZATION_STEPS:
        sep()
        print(f"  {BOLD}{step['name']}{RESET}")
        print(f"  {DIM}{step['description']}{RESET}\n")
        time.sleep(0.4)

        robust_ok = step['robustness'] >= ROBUSTNESS_THRESHOLD
        robust_color = GREEN if robust_ok else RED

        print(f"  Accuracy              {bar(step['accuracy'])}")
        print(f"  Adversarial robustness{bar(step['robustness'], good_thresh=80)}")

        # Delta from previous step
        if prev_robust is not None:
            delta = step['robustness'] - prev_robust
            delta_color = GREEN if delta >= 0 else RED
            print(f"  Robustness change     {delta_color}{delta:+.1f} points vs previous step{RESET}")

        # Size
        size_str = f"{step['size_mb']:,} MB"
        print(f"  Model size            {CYAN}{size_str}{RESET}")

        # Deployment gate
        gate_color = GREEN if robust_ok else RED
        gate_text  = "✔  DEPLOYMENT AUTHORIZED" if robust_ok else "✘  DEPLOYMENT BLOCKED — TEVV RE-VALIDATION REQUIRED"
        print(f"\n  {gate_color}{BOLD}{gate_text}{RESET}")

        if step['note']:
            if "⚠" in step['note'] or "THRESHOLD" in step['note']:
                print(f"\n  {RED}Security note: {step['note']}{RESET}")
            else:
                print(f"\n  {YELLOW}Security note: {step['note']}{RESET}")

        prev_robust = step['robustness']
        print()
        time.sleep(0.3)

    sep("═")
    print(f"\n  {BOLD}KEY TAKEAWAYS:{RESET}\n")
    takeaways = [
        ("Fine-tuning",   "Encodes sensitive data in weights → model inversion risk"),
        ("Overfitting",   "Memorizes training data → extraction risk + poor generalization"),
        ("Pruning",       "Reduces robustness → adversarial testing mandatory after"),
        ("Quantization",  "Further reduces robustness → TEVV re-validation required"),
        ("Edge deploy",   "Physical model access risk — model theft and reverse engineering"),
        ("TEVV gate",     "Any optimization step = treat model as new for validation purposes"),
    ]
    for term, lesson in takeaways:
        print(f"  {CYAN}{BOLD}{term:<16}{RESET} {lesson}")

    print()
    sep("═")
    print(f"\n  {BOLD}{CYAN}TRY IT:{RESET} Change ROBUSTNESS_THRESHOLD to 70.0 and re-run.")
    print(f"  Observe which steps now pass — and consider whether that threshold")
    print(f"  is acceptable for a production security tool.\n")
    sep("═")

if __name__ == "__main__":
    try:
        run()
    except KeyboardInterrupt:
        print("\n  Demo interrupted.")
        sys.exit(0)
