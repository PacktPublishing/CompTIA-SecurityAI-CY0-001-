#!/usr/bin/env python3
"""
SecAI+ CY0-001 | Episode 31 Demo
AI Cost Monitoring and Resource Abuse Detection
────────────────────────────────────────────────
Simulates token usage tracking, per-user quota enforcement,
cost anomaly detection, behavioral fingerprinting for automated
abuse, and cross-layer resource correlation.
"""

import time, statistics
from collections import defaultdict
from datetime import datetime

RESET  = "\033[0m";  BOLD   = "\033[1m"
TEAL   = "\033[36m"; BLUE   = "\033[34m"
GREEN  = "\033[32m"; YELLOW = "\033[33m"
RED    = "\033[31m"; GREY   = "\033[90m"

def banner(t):
    print(f"\n{BOLD}{TEAL}{'─'*66}\n  {t}\n{'─'*66}{RESET}")

def check(label, status, detail=""):
    icons = {"PASS":f"{GREEN}[PASS]{RESET}", "WARN":f"{YELLOW}[WARN]{RESET}",
             "FAIL":f"{RED}[FAIL]{RESET}", "INFO":f"{BLUE}[INFO]{RESET}"}
    icon = icons.get(status, icons["INFO"])
    print(f"  {icon}  {label:<40}  {GREY}{detail}{RESET}")
    time.sleep(0.04)

def section(t):
    print(f"\n{BOLD}{BLUE}▶  {t}{RESET}")

# ── Cost governance config ────────────────────────────────────────────────
CONFIG = {
    "token_ceiling_per_req":   4096,
    "daily_token_quota":       50000,
    "cost_per_1k_tokens":      0.002,
    "cost_alert_threshold":    5.00,    # USD/day
    "burst_window_sec":        10,
    "burst_request_threshold": 5,
    "gpu_saturation_pct":      85,
    "storage_growth_alert_gb": 0.5,
}

# ── Per-user usage state ──────────────────────────────────────────────────
user_tokens   = defaultdict(int)
user_costs    = defaultdict(float)
user_requests = defaultdict(list)  # timestamps
session_log   = []

all_results = []

def record(label, status, detail=""):
    all_results.append(status)
    check(label, status, detail)

def process_request(user: str, tokens: int, ts_offset_sec: float = 0):
    now = datetime(2026, 3, 17, 10, 0, 0).timestamp() + ts_offset_sec
    cost = (tokens / 1000) * CONFIG["cost_per_1k_tokens"]

    user_tokens[user]   += tokens
    user_costs[user]    += cost
    user_requests[user].append(now)

    entry = {"user": user, "tokens": tokens, "cost": cost, "ts": now}
    session_log.append(entry)
    return entry

# ── Simulate usage sessions ───────────────────────────────────────────────
# Normal users
for i in range(8):
    process_request("alice", 200 + i * 15, ts_offset_sec=i * 120)
for i in range(5):
    process_request("bob",   350 + i * 20, ts_offset_sec=i * 200)

# Oversized single request (cost amplification)
process_request("carol", 8500, ts_offset_sec=300)

# Quota abuse (high volume user)
for i in range(30):
    process_request("dave", 1800, ts_offset_sec=i * 30)

# Burst / scripted activity (5 requests in 8 seconds)
for i in range(6):
    process_request("eve", 210, ts_offset_sec=i * 1.2)

# ── Infrastructure resource state ─────────────────────────────────────────
INFRA = {
    "gpu_utilization_pct": 91,    # above threshold
    "storage_growth_gb":   0.7,   # above threshold
    "cross_layer_spike": {"user": "dave", "endpoint": "/v1/inference", "tokens_24h": 54000},
}

banner("SecAI+  |  Episode 31  |  Cost and Resource Abuse Monitor")

# 1. Per-request token ceiling
section("Per-Request Token Ceiling")
for entry in session_log:
    tok = entry["tokens"]
    ok  = tok <= CONFIG["token_ceiling_per_req"]
    if not ok:
        record(f"Token ceiling: {entry['user']}", "FAIL",
               f"{tok} tokens exceeds ceiling of {CONFIG['token_ceiling_per_req']}")

passed_ceiling = sum(1 for e in session_log if e["tokens"] <= CONFIG["token_ceiling_per_req"])
record("Ceiling compliance overall", "PASS" if passed_ceiling == len(session_log) else "WARN",
       f"{passed_ceiling}/{len(session_log)} requests within ceiling")

# 2. Daily quota enforcement
section("Daily Token Quota Enforcement")
for user, total in user_tokens.items():
    ok = total <= CONFIG["daily_token_quota"]
    record(f"Daily quota: {user:<8}", "PASS" if ok else "FAIL",
           f"{total:,} / {CONFIG['daily_token_quota']:,} tokens  "
           f"cost=${user_costs[user]:.3f}")

# 3. Cost anomaly detection
section("Cost Anomaly Detection")
total_cost = sum(user_costs.values())
record("Total session cost",
       "PASS" if total_cost <= CONFIG["cost_alert_threshold"] else "FAIL",
       f"${total_cost:.3f} (threshold: ${CONFIG['cost_alert_threshold']:.2f})")

for user, cost in user_costs.items():
    user_share = cost / max(total_cost, 0.001) * 100
    if user_share > 60:
        record(f"Cost concentration: {user}", "WARN",
               f"{user_share:.0f}% of session cost — possible cost amplification")

# 4. Behavioral fingerprinting (burst detection)
section("Behavioral Fingerprinting — Burst Detection")
for user, timestamps in user_requests.items():
    if len(timestamps) < 2:
        continue
    # Count requests within burst window
    bursts = 0
    for i, t in enumerate(timestamps):
        window_count = sum(1 for t2 in timestamps if 0 <= t2 - t <= CONFIG["burst_window_sec"])
        bursts = max(bursts, window_count)
    if bursts >= CONFIG["burst_request_threshold"]:
        record(f"Burst pattern: {user}", "FAIL",
               f"{bursts} requests within {CONFIG['burst_window_sec']}s — scripted/bot activity")
    else:
        record(f"Burst pattern: {user}", "PASS",
               f"max {bursts} requests in {CONFIG['burst_window_sec']}s window")

# 5. Cross-layer resource correlation
section("Cross-Layer Resource Correlation")
record("GPU utilization",
       "PASS" if INFRA["gpu_utilization_pct"] < CONFIG["gpu_saturation_pct"] else "FAIL",
       f"{INFRA['gpu_utilization_pct']}% (threshold: {CONFIG['gpu_saturation_pct']}%)")
record("Storage growth",
       "PASS" if INFRA["storage_growth_gb"] < CONFIG["storage_growth_alert_gb"] else "WARN",
       f"+{INFRA['storage_growth_gb']} GB (alert at >{CONFIG['storage_growth_alert_gb']} GB)")
spike = INFRA["cross_layer_spike"]
record(f"Cross-layer spike: {spike['user']}", "FAIL",
       f"{spike['tokens_24h']:,} tokens/24h on {spike['endpoint']} — correlate to identity investigation")

banner("Summary")
n_pass = all_results.count("PASS")
n_warn = all_results.count("WARN")
n_fail = all_results.count("FAIL")
print(f"  {GREEN}PASS{RESET}  {n_pass}/{len(all_results)}")
print(f"  {YELLOW}WARN{RESET}  {n_warn}/{len(all_results)}")
print(f"  {RED}FAIL{RESET}  {n_fail}/{len(all_results)}")

print(f"\n{BOLD}{TEAL}Exam Key Concepts — Episode 31{RESET}")
for c, n in [
    ("Economic DoS",          "High-volume requests cause cost harm without exfiltration"),
    ("Token: preventive+detective", "Ceilings block; trend analysis detects growth"),
    ("Behavioral fingerprinting", "Burst/scripted patterns close the rate-limit gap"),
    ("Cross-layer correlation","Connect token, GPU, storage spikes to specific identities"),
    ("Escalation required",   "Detected but unacted anomaly = response integration gap"),
]:
    print(f"  {TEAL}•{RESET}  {BOLD}{c:<28}{RESET}  {GREY}{n}{RESET}")

print(f"""
{BOLD}{'─'*66}
Try It — Student Exercise
{'─'*66}{RESET}
1. Lower daily_token_quota to 10000 and observe which users fail.
2. Raise burst_request_threshold to 8 — does eve still trigger?
3. Add a new user "ivan" with 100 requests of 2000 tokens each
   and watch the cross-layer spike alert fire.
{GREY}SecAI+ | CY0-001 | Episode 31{RESET}
""")
