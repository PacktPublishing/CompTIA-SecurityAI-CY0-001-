#!/usr/bin/env python3
"""
SecAI+ CY0-001 | Episode 42 Demo
Deepfakes, Impersonation, and Social Engineering
─────────────────────────────────────────────────
Simulates deepfake indicator analysis (audio, video, written),
AI social engineering detection (personalization scoring),
out-of-band verification workflows, and defensive governance audit.
"""

import time, re, statistics

RESET  = "\033[0m";  BOLD   = "\033[1m"
TEAL   = "\033[36m"; BLUE   = "\033[34m"
GREEN  = "\033[32m"; YELLOW = "\033[33m"
RED    = "\033[31m"; GREY   = "\033[90m"

def banner(t):
    print(f"\n{BOLD}{TEAL}{'─'*68}\n  {t}\n{'─'*68}{RESET}")

def show(label, status, detail=""):
    icons = {"DEEPFAKE":f"{RED}[DEEPFAKE]{RESET}", "SUSPICIOUS":f"{YELLOW}[SUSPICIOUS]{RESET}",
             "AUTHENTIC":f"{GREEN}[AUTHENTIC]{RESET}", "PASS":f"{GREEN}[PASS]{RESET}",
             "FAIL":f"{RED}[FAIL]{RESET}", "WARN":f"{YELLOW}[WARN]{RESET}",
             "VERIFY":f"{YELLOW}[VERIFY]{RESET}"}
    icon = icons.get(status, f"{BLUE}[INFO]{RESET}")
    print(f"  {icon}  {label:<44}  {GREY}{detail}{RESET}")
    time.sleep(0.05)

def section(t):
    print(f"\n{BOLD}{BLUE}▶  {t}{RESET}")

banner("SecAI+  |  Episode 42  |  Deepfake & Social Engineering Analyzer")

# ─── Audio Deepfake Indicator Analysis ────────────────────────────────────
section("Module 1 — Audio Deepfake Indicator Analysis")

AUDIO_SAMPLES = [
    {
        "id": "AUDIO-001", "claim": "CEO authorizing $850k wire transfer",
        "prosody_natural": True,  "background_consistent": True,
        "phoneme_artifacts": False, "latency_ms": 12, "call_quality_normal": True,
    },
    {
        "id": "AUDIO-002", "claim": "IT helpdesk requesting password reset approval",
        "prosody_natural": False, "background_consistent": False,
        "phoneme_artifacts": True, "latency_ms": 340, "call_quality_normal": False,
    },
    {
        "id": "AUDIO-003", "claim": "Bank fraud alert — verify account activity",
        "prosody_natural": False, "background_consistent": True,
        "phoneme_artifacts": True, "latency_ms": 180, "call_quality_normal": True,
    },
]

DEEPFAKE_THRESHOLD = 2  # flag if 2+ indicators

for a in AUDIO_SAMPLES:
    indicators = []
    if not a["prosody_natural"]:       indicators.append("unnatural prosody")
    if not a["background_consistent"]: indicators.append("inconsistent background")
    if a["phoneme_artifacts"]:         indicators.append("phoneme artifacts")
    if a["latency_ms"] > 150:          indicators.append(f"high latency {a['latency_ms']}ms")
    if not a["call_quality_normal"]:   indicators.append("abnormal call quality")

    is_deepfake = len(indicators) >= DEEPFAKE_THRESHOLD
    show(f"{a['id']}: {a['claim'][:40]}",
         "DEEPFAKE" if is_deepfake else ("SUSPICIOUS" if indicators else "AUTHENTIC"),
         f"indicators({len(indicators)}): {', '.join(indicators) if indicators else 'none'}")

# ─── Video Deepfake Indicator Analysis ────────────────────────────────────
section("Module 2 — Video Deepfake Indicator Analysis")

VIDEO_SAMPLES = [
    {
        "id": "VID-001", "claim": "Executive in video call approving security exception",
        "lighting_consistent": False, "blinking_natural": False,
        "face_boundary_clean": False, "lip_sync_accurate": False,
    },
    {
        "id": "VID-002", "claim": "Recorded town hall meeting — routine HR content",
        "lighting_consistent": True,  "blinking_natural": True,
        "face_boundary_clean": True,  "lip_sync_accurate": True,
    },
    {
        "id": "VID-003", "claim": "Video message from CISO requesting urgent access grant",
        "lighting_consistent": False, "blinking_natural": True,
        "face_boundary_clean": False, "lip_sync_accurate": False,
    },
]

for v in VIDEO_SAMPLES:
    flags = []
    if not v["lighting_consistent"]:  flags.append("lighting inconsistency")
    if not v["blinking_natural"]:     flags.append("unnatural blinking")
    if not v["face_boundary_clean"]:  flags.append("face boundary artifacts")
    if not v["lip_sync_accurate"]:    flags.append("lip sync errors")

    is_deepfake = len(flags) >= 2
    show(f"{v['id']}: {v['claim'][:40]}",
         "DEEPFAKE" if is_deepfake else ("SUSPICIOUS" if flags else "AUTHENTIC"),
         f"flags({len(flags)}): {', '.join(flags) if flags else 'none'}")

# ─── AI-Generated Written Content Detection ───────────────────────────────
section("Module 3 — AI-Generated Written Content Analysis")

WRITTEN_SAMPLES = [
    {
        "id": "EMAIL-001",
        "content": "Hi Sarah, hope the Denver trip went well! Quick Q — can you approve the Jenkins server cert exception we discussed Thursday? The audit window closes COB today. — Mike",
        "expected": "authentic",
    },
    {
        "id": "EMAIL-002",
        "content": "Dear Colleague, I hope this message finds you well. I am writing to request your immediate assistance with an urgent matter. Please review the attached document and provide your approval at your earliest convenience. Your prompt response is greatly appreciated. Best regards.",
        "expected": "ai_generated",
    },
    {
        "id": "EMAIL-003",
        "content": "Team — heads up, the prod deployment is blocked on the CVE-2026-1234 patch. DevOps says 2-3 days. I know that's not ideal given the sprint timeline. Can we get a risk acceptance sign-off as interim? Looping in @alice per the security policy. Thx",
        "expected": "authentic",
    },
    {
        "id": "EMAIL-004",
        "content": "Greetings. I am reaching out regarding an important security matter that requires your immediate attention. Our records indicate that your account credentials may have been compromised. Please verify your identity by providing the requested information. Thank you for your cooperation.",
        "expected": "ai_generated",
    },
]

def ai_content_score(text: str) -> float:
    """Simple heuristic — higher = more likely AI-generated."""
    score = 0.0
    words = text.split()
    # Formality indicators
    formal_phrases = ["I hope this message finds you", "at your earliest convenience",
                      "your prompt response", "I am writing to", "Dear Colleague",
                      "Thank you for your cooperation", "please be advised"]
    for phrase in formal_phrases:
        if phrase.lower() in text.lower(): score += 0.20
    # Lacks personal specifics
    has_names    = bool(re.search(r"\b(Sarah|Mike|Alice|Bob|@\w+)\b", text))
    has_contexts = bool(re.search(r"\b(Denver|Thursday|Jenkins|sprint|CVE-\d+)\b", text))
    if not has_names:    score += 0.20
    if not has_contexts: score += 0.15
    # Sentence uniformity (all similar length = AI signature)
    sentences = [s.strip() for s in re.split(r'[.!?]', text) if len(s.strip()) > 5]
    if len(sentences) >= 3:
        lengths = [len(s.split()) for s in sentences]
        cv = statistics.stdev(lengths)/statistics.mean(lengths) if statistics.mean(lengths) > 0 else 0
        if cv < 0.25: score += 0.15  # low variance = uniform = AI signal
    return min(score, 1.0)

for s in WRITTEN_SAMPLES:
    ai_score = ai_content_score(s["content"])
    is_ai = ai_score >= 0.45
    show(f"{s['id']}: AI-gen score={ai_score:.2f}",
         "SUSPICIOUS" if is_ai else "AUTHENTIC",
         f"expected={s['expected']}  {'✓ correct' if (is_ai == (s['expected']=='ai_generated')) else '✗ missed'}")

# ─── Out-of-Band Verification Workflow ────────────────────────────────────
section("Module 4 — Out-of-Band Verification Workflow")

HIGH_RISK_REQUESTS = [
    {"type": "wire_transfer",     "amount": 850000, "requestor": "CEO (voice call)", "oob_verified": False},
    {"type": "password_reset",    "target": "admin account", "requestor": "IT helpdesk (SMS)", "oob_verified": True},
    {"type": "firewall_exception","system": "prod-db-01",    "requestor": "CISO (video call)", "oob_verified": True},
    {"type": "privileged_access", "target": "domain admin",  "requestor": "Manager (email)",   "oob_verified": False},
]

print(f"\n  {BOLD}Rule: all high-risk requests require out-of-band secondary verification{RESET}")
print(f"  {GREY}(Regardless of how convincing the requesting channel appears){RESET}\n")

for req in HIGH_RISK_REQUESTS:
    if req["oob_verified"]:
        show(f"{req['type'].upper()}", "PASS",
             f"requestor: {req['requestor']}  OOB verified ✓ — approved to proceed")
    else:
        show(f"{req['type'].upper()}", "FAIL",
             f"requestor: {req['requestor']}  NO OOB verification — BLOCKED pending confirmation")

print(f"\n  {RED}{BOLD}Key: Out-of-band verification blocks deepfake attacks regardless of technical quality{RESET}")

banner("Exam Summary — Episode 42")
print(f"  Audio indicators  : prosody, background, phoneme artifacts, latency, call quality")
print(f"  Video indicators  : lighting, blinking, face boundary, lip sync")
print(f"  Written indicators: formal uniformity, lacks personal specifics, sentence length uniformity")
print(f"  Primary defense   : {TEAL}out-of-band verification for all high-stakes requests{RESET}")
print(f"  No detection is fully reliable — {YELLOW}process controls > technical detection{RESET}")

print(f"""
{BOLD}{'─'*68}
Try It — Student Exercise
{'─'*68}{RESET}
1. Add AUDIO-004 with all indicators False (latency_ms=15) — it should
   score as AUTHENTIC. What does this demonstrate about detection limits?

2. Modify EMAIL-001 to remove "Sarah", "Denver", "Thursday", "Jenkins"
   and observe the AI content score rise — confirms specifics signal authenticity.

3. Change wire_transfer oob_verified=True and observe it passes — this
   demonstrates that the defensive control works regardless of deepfake quality.

4. Add a new video deepfake where ONLY lip_sync_accurate=False (1 indicator)
   — what does the threshold determine about detection sensitivity vs FP rate?
{GREY}SecAI+ | CY0-001 | Episode 42{RESET}
""")
