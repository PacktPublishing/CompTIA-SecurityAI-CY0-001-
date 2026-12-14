#!/usr/bin/env python3
"""
SecAI+ CY0-001 | Episode 21 Demo
Token Limits, Rate Controls, and Modality Restrictions
───────────────────────────────────────────────────────
Simulates a resource governance layer: token ceiling enforcement,
rate limiting with burst detection, modality restriction, cost
telemetry, and adaptive threshold alerting.
"""

import time, collections

RESET  = "\033[0m";  BOLD   = "\033[1m"
TEAL   = "\033[36m"; BLUE   = "\033[34m"
GREEN  = "\033[32m"; YELLOW = "\033[33m"
RED    = "\033[31m"; GREY   = "\033[90m"

def banner(t):
    w = 66
    print(f"\n{BOLD}{TEAL}{'─'*w}\n  {t}\n{'─'*w}{RESET}")

def result(label, status, detail=""):
    icons = {"PASS":f"{GREEN}[PASS]{RESET}","WARN":f"{YELLOW}[WARN]{RESET}",
             "BLOCK":f"{RED}[BLOCK]{RESET}","INFO":f"{BLUE}[INFO]{RESET}"}
    icon = icons.get(status, icons["INFO"])
    print(f"  {icon}  {label:<38}  {GREY}{detail}{RESET}")
    time.sleep(0.04)

# ── Resource governance config ────────────────────────────────────────────
CONFIG = {
    "token_ceiling":         4096,
    "max_requests_per_min":  10,
    "burst_threshold":       4,        # requests within 5 seconds = burst
    "allowed_modalities":    {"text", "json"},
    "cost_per_1k_tokens":    0.002,    # USD
    "cost_alert_threshold":  0.50,     # USD per session
    "max_file_size_kb":      512,
}

# ── Session state ─────────────────────────────────────────────────────────
session_tokens_used  = 0
session_cost_usd     = 0.0
request_timestamps   = collections.deque()

def estimate_tokens(text: str) -> int:
    return max(1, len(text) // 4)

def check_burst(now: float) -> bool:
    cutoff = now - 5.0
    while request_timestamps and request_timestamps[0] < cutoff:
        request_timestamps.popleft()
    return len(request_timestamps) >= CONFIG["burst_threshold"]

def resource_gate(request: dict) -> dict:
    global session_tokens_used, session_cost_usd
    blocked = False
    flags = []
    now = time.time()

    content   = request.get("content", "")
    modality  = request.get("modality", "text")
    file_kb   = request.get("file_size_kb", 0)
    tokens    = estimate_tokens(content)

    # 1. Token ceiling
    tok_ok = tokens <= CONFIG["token_ceiling"]
    result("Token ceiling check",
           "PASS" if tok_ok else "BLOCK",
           f"~{tokens} tokens (ceiling: {CONFIG['token_ceiling']})")
    if not tok_ok:
        blocked = True; flags.append("token_ceiling_exceeded")

    # 2. Modality restriction
    mod_ok = modality in CONFIG["allowed_modalities"]
    result("Modality restriction",
           "PASS" if mod_ok else "BLOCK",
           f"'{modality}' {'allowed' if mod_ok else 'not permitted'}")
    if not mod_ok:
        blocked = True; flags.append(f"modality_{modality}_blocked")

    # 3. File size
    if file_kb > 0:
        size_ok = file_kb <= CONFIG["max_file_size_kb"]
        result("File size validation",
               "PASS" if size_ok else "BLOCK",
               f"{file_kb} KB (max: {CONFIG['max_file_size_kb']} KB)")
        if not size_ok:
            blocked = True; flags.append("file_size_exceeded")

    # 4. Rate limit
    req_count = len(request_timestamps)
    rate_ok = req_count < CONFIG["max_requests_per_min"]
    result("Rate limit",
           "PASS" if rate_ok else "BLOCK",
           f"{req_count+1}/{CONFIG['max_requests_per_min']} req/min")
    if not rate_ok:
        blocked = True; flags.append("rate_limit_exceeded")

    # 5. Burst detection
    burst = check_burst(now)
    result("Burst detection",
           "WARN" if burst else "PASS",
           "rapid-fire pattern detected" if burst else "normal submission cadence")
    if burst:
        flags.append("burst_detected")

    # 6. Cost telemetry (only if not blocked)
    if not blocked:
        cost = (tokens / 1000) * CONFIG["cost_per_1k_tokens"]
        session_tokens_used += tokens
        session_cost_usd    += cost
        cost_ok = session_cost_usd <= CONFIG["cost_alert_threshold"]
        result("Cost telemetry",
               "PASS" if cost_ok else "WARN",
               f"+${cost:.4f}  session total: ${session_cost_usd:.4f}")
        if not cost_ok:
            flags.append("cost_alert_triggered")

    request_timestamps.append(now)
    return {"allowed": not blocked, "flags": flags, "tokens": tokens}

# ── Test requests ─────────────────────────────────────────────────────────
REQUESTS = [
    {"label": "Normal text query",
     "content": "What are the top 5 security risks for AI systems?",
     "modality": "text", "file_size_kb": 0},

    {"label": "Oversized context (5000+ tokens)",
     "content": "X" * 21000,
     "modality": "text", "file_size_kb": 0},

    {"label": "Blocked modality: audio",
     "content": "Transcribe this audio clip.",
     "modality": "audio", "file_size_kb": 0},

    {"label": "Oversized file upload",
     "content": "Analyze this document.",
     "modality": "text", "file_size_kb": 1024},

    {"label": "Normal JSON request",
     "content": '{"query": "list current policies"}',
     "modality": "json", "file_size_kb": 0},

    # Burst simulation — 4 rapid requests
    {"label": "Burst request 1/4", "content": "ping", "modality": "text", "file_size_kb": 0},
    {"label": "Burst request 2/4", "content": "ping", "modality": "text", "file_size_kb": 0},
    {"label": "Burst request 3/4", "content": "ping", "modality": "text", "file_size_kb": 0},
    {"label": "Burst request 4/4", "content": "ping", "modality": "text", "file_size_kb": 0},
]

banner("SecAI+  |  Episode 21  |  Resource Governance Layer")

totals = {"allowed": 0, "blocked": 0}

for i, req in enumerate(REQUESTS, 1):
    print(f"\n{BOLD}Request {i}: {req['label']}{RESET}")
    res = resource_gate(req)
    verdict = f"{GREEN}ALLOWED{RESET}" if res["allowed"] else f"{RED}BLOCKED{RESET}"
    suffix  = f"  {GREY}({', '.join(res['flags'])}){RESET}" if res["flags"] else ""
    print(f"  → {verdict}{suffix}")
    totals["allowed" if res["allowed"] else "blocked"] += 1

banner("Session Telemetry Summary")
print(f"  Requests allowed  : {GREEN}{totals['allowed']}{RESET}")
print(f"  Requests blocked  : {RED}{totals['blocked']}{RESET}")
print(f"  Total tokens used : {session_tokens_used:,}")
print(f"  Session cost      : ${session_cost_usd:.4f} USD")
cost_status = f"{RED}ALERT{RESET}" if session_cost_usd > CONFIG["cost_alert_threshold"] else f"{GREEN}NORMAL{RESET}"
print(f"  Cost threshold    : ${CONFIG['cost_alert_threshold']:.2f} → {cost_status}")

print(f"\n{BOLD}{TEAL}Exam Key Concepts — Episode 21{RESET}")
for concept, note in [
    ("Resource = security control", "Token limits and rate limits prevent DoS, cost amplification, extraction"),
    ("Token ceiling",               "Limits context size, reduces adversarial leverage, enforces data minimization"),
    ("Rate limiting trigger",       "Model extraction requires high query volume — rate limits obstruct this"),
    ("Modality restriction",        "Capability minimization at gateway level — unused channels = attack surface"),
    ("Cost anomaly detection",      "Unexplained cost spikes signal abuse — a detective resource control"),
]:
    print(f"  {TEAL}•{RESET}  {BOLD}{concept:<30}{RESET}  {GREY}{note}{RESET}")

print(f"""
{BOLD}{'─'*66}
Try It — Student Exercise
{'─'*66}{RESET}
1. Lower token_ceiling to 100 — observe which additional requests block.

2. Set burst_threshold = 2 and observe the burst warning appear sooner.

3. Add "image" to allowed_modalities and rerun — request 3 should pass.

4. Lower cost_alert_threshold to 0.001 and watch cost alerts trigger
   on even small requests — useful for billing governance testing.

{GREY}SecAI+ | CY0-001 | Episode 21{RESET}
""")
