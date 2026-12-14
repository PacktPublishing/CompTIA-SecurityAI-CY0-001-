#!/usr/bin/env python3
"""
SecAI+ CY0-001 | Episode 18 Demo
Model Hardening and Defensive Architecture
──────────────────────────────────────────
Simulates a model hardening audit: evaluates a mock AI system
configuration for capability scope, adversarial training indicators,
architectural segmentation, and regression testing discipline.
"""

import sys, time

# ── ANSI color helpers ─────────────────────────────────────────────────────
RESET  = "\033[0m"
BOLD   = "\033[1m"
TEAL   = "\033[36m"
BLUE   = "\033[34m"
GREEN  = "\033[32m"
YELLOW = "\033[33m"
RED    = "\033[31m"
GREY   = "\033[90m"

def banner(text):
    w = 66
    print(f"\n{BOLD}{TEAL}{'─'*w}")
    print(f"  {text}")
    print(f"{'─'*w}{RESET}")

def section(text):
    print(f"\n{BOLD}{BLUE}▶  {text}{RESET}")

def result(label, status, detail=""):
    icons = {"PASS": f"{GREEN}[PASS]{RESET}", "WARN": f"{YELLOW}[WARN]{RESET}", "FAIL": f"{RED}[FAIL]{RESET}"}
    icon = icons.get(status, f"{GREY}[INFO]{RESET}")
    pad = 42
    line = f"  {icon}  {label:<{pad}}"
    if detail:
        line += f"  {GREY}{detail}{RESET}"
    print(line)

def pause():
    time.sleep(0.08)

# ── Mock AI system configuration ───────────────────────────────────────────
SYSTEM_CONFIG = {
    "model_id": "secai-classifier-v3",
    "enabled_capabilities": ["inference", "code_generation", "file_output", "system_guidance"],
    "context_window_tokens": 128000,
    "output_modalities": ["text", "code", "json", "csv", "shell_script"],
    "adversarial_training": True,
    "confidence_calibration": True,
    "boundary_stress_tested": False,
    "training_env_isolated": True,
    "inference_admin_separated": False,
    "api_endpoints_controlled": True,
    "version_rollback_available": True,
    "regression_tests_after_update": False,
    "last_regression_test": None,
    "last_update": "2025-03-10",
}

# ── Check definitions ──────────────────────────────────────────────────────
UNNECESSARY_CAPS = {"code_generation", "file_output", "system_guidance"}
RISKY_MODALITIES = {"shell_script", "code"}
MAX_SAFE_TOKENS  = 32768

checks = []

def check(label, status, detail=""):
    checks.append(status)
    result(label, status, detail)
    pause()

# ── Run audit ─────────────────────────────────────────────────────────────
banner("SecAI+  |  Episode 18  |  Model Hardening Audit")
print(f"  Target system : {BOLD}{SYSTEM_CONFIG['model_id']}{RESET}")
print(f"  Last updated  : {SYSTEM_CONFIG['last_update']}")

# 1. Capability minimization
section("Pillar 1 — Capability Minimization")
enabled = set(SYSTEM_CONFIG["enabled_capabilities"])
unnecessary = enabled & UNNECESSARY_CAPS
if unnecessary:
    check("Capability scope", "FAIL",
          f"unnecessary: {', '.join(sorted(unnecessary))}")
else:
    check("Capability scope", "PASS", "minimal — only required capabilities enabled")

risky_out = set(SYSTEM_CONFIG["output_modalities"]) & RISKY_MODALITIES
if risky_out:
    check("Output modality restriction", "WARN",
          f"risky modalities enabled: {', '.join(sorted(risky_out))}")
else:
    check("Output modality restriction", "PASS")

if SYSTEM_CONFIG["context_window_tokens"] > MAX_SAFE_TOKENS:
    check("Context window size", "WARN",
          f"{SYSTEM_CONFIG['context_window_tokens']:,} tokens — exceeds {MAX_SAFE_TOKENS:,} safe ceiling")
else:
    check("Context window size", "PASS",
          f"{SYSTEM_CONFIG['context_window_tokens']:,} tokens within threshold")

# 2. Adversarial training & robustness
section("Pillar 2 — Adversarial Training and Robustness")
check("Adversarial training enabled",
      "PASS" if SYSTEM_CONFIG["adversarial_training"] else "FAIL")
check("Confidence calibration",
      "PASS" if SYSTEM_CONFIG["confidence_calibration"] else "WARN")
check("Boundary stress-testing completed",
      "PASS" if SYSTEM_CONFIG["boundary_stress_tested"] else "WARN",
      "thresholds not yet stress-tested" if not SYSTEM_CONFIG["boundary_stress_tested"] else "")

# 3. Architectural segmentation
section("Pillar 3 — Architectural Segmentation and Isolation")
check("Training env isolated from inference",
      "PASS" if SYSTEM_CONFIG["training_env_isolated"] else "FAIL")
check("Inference / admin interface separation",
      "PASS" if SYSTEM_CONFIG["inference_admin_separated"] else "FAIL",
      "admin endpoints share inference surface" if not SYSTEM_CONFIG["inference_admin_separated"] else "")
check("Controlled API exposure",
      "PASS" if SYSTEM_CONFIG["api_endpoints_controlled"] else "FAIL")

# 4. Regression testing & lifecycle
section("Pillar 4 — Regression Testing and Continuous Hardening")
check("Version rollback capability",
      "PASS" if SYSTEM_CONFIG["version_rollback_available"] else "FAIL")
check("Regression tests run after last update",
      "PASS" if SYSTEM_CONFIG["regression_tests_after_update"] else "FAIL",
      f"update {SYSTEM_CONFIG['last_update']} — no regression run recorded"
      if not SYSTEM_CONFIG["regression_tests_after_update"] else "")
check("Regression test record on file",
      "PASS" if SYSTEM_CONFIG["last_regression_test"] else "FAIL",
      "no timestamp recorded" if not SYSTEM_CONFIG["last_regression_test"] else
      SYSTEM_CONFIG["last_regression_test"])

# ── Summary ────────────────────────────────────────────────────────────────
banner("Audit Summary")
n_pass = checks.count("PASS")
n_warn = checks.count("WARN")
n_fail = checks.count("FAIL")
total  = len(checks)

print(f"  {GREEN}PASS{RESET}  {n_pass}/{total}")
print(f"  {YELLOW}WARN{RESET}  {n_warn}/{total}")
print(f"  {RED}FAIL{RESET}  {n_fail}/{total}")

if n_fail == 0 and n_warn == 0:
    verdict = f"{GREEN}{BOLD}✔  Hardening posture: STRONG{RESET}"
elif n_fail == 0:
    verdict = f"{YELLOW}{BOLD}⚠  Hardening posture: ACCEPTABLE (warnings require remediation){RESET}"
else:
    verdict = f"{RED}{BOLD}✘  Hardening posture: INSUFFICIENT ({n_fail} critical gap(s) found){RESET}"
print(f"\n  {verdict}\n")

# ── Exam key concepts recap ────────────────────────────────────────────────
print(f"{BOLD}{TEAL}Exam Key Concepts — Episode 18{RESET}")
concepts = [
    ("Hardening vs patching",          "Hardening is proactive; patching is reactive"),
    ("Capability minimization",        "Disable all features not required by business need"),
    ("Adversarial training",           "Proactive robustness — but can introduce bias if mismanaged"),
    ("Segmentation trigger",           "Public-interface compromise → retraining = segmentation failure"),
    ("Regression testing trigger",     "Mitigated vuln reappears after update = regression test missing"),
    ("Context window governance",      "Large windows risk sensitive data retention across sessions"),
]
for concept, note in concepts:
    print(f"  {TEAL}•{RESET}  {BOLD}{concept:<32}{RESET}  {GREY}{note}{RESET}")

# ── Try it ─────────────────────────────────────────────────────────────────
print(f"""
{BOLD}{'─'*66}
Try It — Student Exercise
{'─'*66}{RESET}
Modify SYSTEM_CONFIG above to simulate these hardening scenarios:

  1. Remove "code_generation" and "file_output" from enabled_capabilities
     → The capability scope check should turn to PASS

  2. Set inference_admin_separated = True
     → The segmentation FAIL should resolve

  3. Set regression_tests_after_update = True and
     last_regression_test = "2025-03-11"
     → Both lifecycle checks should pass

  4. Reduce context_window_tokens to 8192
     → Context window check resolves to PASS

  Goal: achieve a fully green audit with zero FAIL and zero WARN.
{GREY}SecAI+ | CY0-001 | Episode 18{RESET}
""")
