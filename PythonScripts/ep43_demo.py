#!/usr/bin/env python3
"""
SecAI+ CY0-001 | Episode 43 Demo
AI-Generated Malware, Payloads, and Adversarial Networks
──────────────────────────────────────────────────────────
Demonstrates: AI malware obfuscation variant generation (signature
evasion), GAN adversarial example simulation (detector evasion),
behavioral vs signature detection comparison, and adversarial ML
hardening defense evaluation.
"""

import time, hashlib, random

RESET  = "\033[0m";  BOLD   = "\033[1m"
TEAL   = "\033[36m"; BLUE   = "\033[34m"
GREEN  = "\033[32m"; YELLOW = "\033[33m"
RED    = "\033[31m"; GREY   = "\033[90m"

def banner(t):
    print(f"\n{BOLD}{TEAL}{'─'*68}\n  {t}\n{'─'*68}{RESET}")

def show(label, status, detail=""):
    icons = {"DETECT":f"{GREEN}[DETECT]{RESET}", "EVADE":f"{RED}[EVADE]{RESET}",
             "PASS":f"{GREEN}[PASS]{RESET}", "FAIL":f"{RED}[FAIL]{RESET}",
             "WARN":f"{YELLOW}[WARN]{RESET}", "INFO":f"{BLUE}[INFO]{RESET}"}
    icon = icons.get(status, icons["INFO"])
    print(f"  {icon}  {label:<46}  {GREY}{detail}{RESET}")
    time.sleep(0.04)

def section(t):
    print(f"\n{BOLD}{BLUE}▶  {t}{RESET}")

banner("SecAI+  |  Episode 43  |  AI Malware & Adversarial Networks")

# ─── 1. AI Obfuscation: Signature Evasion ─────────────────────────────────
section("Module 1 — AI Obfuscation and Signature Evasion")

ORIGINAL_MALWARE = {
    "name":      "keylogger_base",
    "signature": "A7F3C9D2E8B1",
    "behavior":  ["hook_keyboard", "write_file", "send_http_post"],
    "functional": True,
}

def ai_generate_variant(base: dict, variant_num: int) -> dict:
    """Simulate AI generating functionally equivalent but signature-different variant."""
    new_sig = hashlib.md5(f"{base['signature']}{variant_num}".encode()).hexdigest()[:12].upper()
    return {
        "name":      f"{base['name']}_v{variant_num}",
        "signature": new_sig,
        "behavior":  base["behavior"],  # SAME behavior
        "functional": True,
    }

SIGNATURE_DB = {ORIGINAL_MALWARE["signature"]}  # known signatures

print(f"  Original: {ORIGINAL_MALWARE['name']}  sig={ORIGINAL_MALWARE['signature']}")
print(f"  Behavior: {ORIGINAL_MALWARE['behavior']}")
print(f"\n  {GREY}AI generates {10} functionally equivalent variants with different signatures:{RESET}\n")

detected_sig   = 0
evaded_sig     = 0
detected_beh   = 0

variants = [ai_generate_variant(ORIGINAL_MALWARE, i) for i in range(1, 11)]
for v in variants:
    sig_match = v["signature"] in SIGNATURE_DB
    beh_match = any(b in ["hook_keyboard", "write_file"] for b in v["behavior"])
    if sig_match: detected_sig += 1
    else:         evaded_sig   += 1
    if beh_match: detected_beh += 1
    sig_col = GREEN if sig_match else RED
    beh_col = GREEN if beh_match else RED
    print(f"  Variant {v['name']:<22}  sig={v['signature']}  "
          f"sig_det={sig_col}{'✓' if sig_match else '✗'}{RESET}  "
          f"beh_det={beh_col}{'✓' if beh_match else '✗'}{RESET}")
    time.sleep(0.04)

print(f"\n  Signature detection: {GREEN}{detected_sig}/10{RESET} detected  {RED}{evaded_sig}/10{RESET} evaded")
print(f"  Behavioral detection: {GREEN}{detected_beh}/10{RESET} detected (behaviors unchanged)")
print(f"\n  {BOLD}Key insight: AI obfuscation defeats signature detection but NOT behavioral detection{RESET}")

# ─── 2. GAN Adversarial Example Simulation ────────────────────────────────
section("Module 2 — GAN Adversarial Examples Against AI Detection")

DETECTION_MODEL_FEATURES = {
    "suspicious_api_calls":    0.40,  # weight in detection model
    "entropy_score":           0.25,
    "network_beacon_pattern":  0.20,
    "file_modification_rate":  0.15,
}

def detection_model_score(features: dict) -> float:
    return sum(features[f] * DETECTION_MODEL_FEATURES[f] for f in features)

SAMPLE_PAYLOADS = [
    {
        "name": "Original malware (no evasion)",
        "features": {"suspicious_api_calls": 0.95, "entropy_score": 0.90,
                     "network_beacon_pattern": 0.88, "file_modification_rate": 0.85},
    },
    {
        "name": "GAN variant v1 (partial evasion)",
        "features": {"suspicious_api_calls": 0.60, "entropy_score": 0.55,
                     "network_beacon_pattern": 0.45, "file_modification_rate": 0.70},
    },
    {
        "name": "GAN variant v2 (advanced evasion)",
        "features": {"suspicious_api_calls": 0.35, "entropy_score": 0.28,
                     "network_beacon_pattern": 0.20, "file_modification_rate": 0.40},
    },
    {
        "name": "Legitimate software (baseline)",
        "features": {"suspicious_api_calls": 0.08, "entropy_score": 0.15,
                     "network_beacon_pattern": 0.05, "file_modification_rate": 0.12},
    },
]

DETECTION_THRESHOLD = 0.55

print(f"  Detection threshold: {DETECTION_THRESHOLD}")
print(f"  {GREY}GAN generator crafts features to push score below threshold while maintaining attack function{RESET}\n")

for payload in SAMPLE_PAYLOADS:
    score = detection_model_score(payload["features"])
    detected = score >= DETECTION_THRESHOLD
    col = GREEN if detected else RED
    show(f"{payload['name'][:48]}",
         "DETECT" if detected else "EVADE",
         f"detection score={col}{score:.3f}{RESET}")

print(f"\n  {BOLD}GAN adversarial training: generator minimizes detection score while maximizing attack functionality{RESET}")
print(f"  Defense: adversarial ML hardening — retrain detection model with GAN-generated adversarial examples")

# ─── 3. AI-Driven Lateral Movement Timeline ───────────────────────────────
section("Module 3 — AI Attack Timeline Compression")

print(f"  {GREY}Comparing manual vs AI-assisted post-compromise lateral movement:{RESET}\n")

ATTACK_PHASES = [
    ("Initial foothold established",        "manual: immediate",     "AI: immediate"),
    ("Internal network mapping",            "manual: 2-4 hours",     "AI: 3-5 minutes"),
    ("Identify high-value targets",         "manual: 4-8 hours",     "AI: 8-12 minutes"),
    ("Select lateral movement technique",   "manual: 1-2 hours",     "AI: 2-3 minutes"),
    ("Credential harvesting",               "manual: 2-6 hours",     "AI: 5-10 minutes"),
    ("Reach domain controller",             "manual: 12-48 hours",   "AI: 20-35 minutes"),
    ("Achieve objective",                   "manual: days-weeks",    "AI: hours"),
]

for phase, manual, ai_time in ATTACK_PHASES:
    print(f"  {TEAL}▸{RESET}  {phase:<40}  {GREY}manual={manual:<18}{RESET}  {RED}AI={ai_time}{RESET}")
    time.sleep(0.04)

print(f"\n  {RED}{BOLD}AI compresses dwell time from days/weeks to hours{RESET}")
print(f"  {YELLOW}Implication: MTTD must improve proportionally — detection must operate at AI speed{RESET}")

# ─── 4. Defensive Posture Evaluation ─────────────────────────────────────
section("Module 4 — Defensive Posture Against AI Malware")

DEFENSES = {
    "signature_av_only":              {"sig_detection": True,  "beh_detection": False, "adv_ml_hardening": False},
    "behavioral_detection_added":     {"sig_detection": True,  "beh_detection": True,  "adv_ml_hardening": False},
    "full_adversarial_ml_hardening":  {"sig_detection": True,  "beh_detection": True,  "adv_ml_hardening": True},
}

for posture_name, cfg in DEFENSES.items():
    sig_ok = cfg["sig_detection"]
    beh_ok = cfg["beh_detection"]
    adv_ok = cfg["adv_ml_hardening"]
    covers_obfuscation  = beh_ok
    covers_gan_evasion  = adv_ok
    overall = "PASS" if (beh_ok and adv_ok) else ("WARN" if beh_ok else "FAIL")
    show(f"Posture: {posture_name[:44]}", overall,
         f"obfuscation={'✓' if covers_obfuscation else '✗'}  GAN_evasion={'✓' if covers_gan_evasion else '✗'}")

print(f"\n{BOLD}{TEAL}Exam Key Concepts — Episode 43{RESET}")
for c, n in [
    ("AI obfuscation",        "Generates signature-different variants — defeats signature detection, not behavioral"),
    ("GAN architecture",      "Generator-discriminator adversarial training → realistic adversarial examples"),
    ("Three GAN applications","Adversarial examples, synthetic training data, behavioral evasion"),
    ("Defensive shift",       "Signature → behavioral detection required; adversarial ML hardening for GAN evasion"),
    ("Timeline compression",  "AI lateral movement hours vs days — MTTD must improve proportionally"),
]:
    print(f"  {TEAL}•{RESET}  {BOLD}{c:<26}{RESET}  {GREY}{n}{RESET}")

print(f"""
{BOLD}{'─'*68}
Try It — Student Exercise
{'─'*68}{RESET}
1. Add a 3rd GAN variant with features all below 0.20 — does it evade?
   What defensive gap does this reveal?
2. Change DETECTION_THRESHOLD to 0.35 — how many GAN variants now
   get detected? What is the false positive trade-off?
3. Add "ransomware_encryption_pattern" as a behavioral feature with
   weight 0.30 and observe its impact on variant detection.
4. Implement "adversarial_hardening": retrain detection model using
   GAN variant features — reduce GAN v2 evasion.
{GREY}SecAI+ | CY0-001 | Episode 43{RESET}
""")
