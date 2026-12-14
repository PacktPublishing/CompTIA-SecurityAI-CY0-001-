#!/usr/bin/env python3
"""
SecAI+ CY0-001 | Episode 35 Demo
AI in the SOC: Augmenting Detection, Triage, and Investigation
───────────────────────────────────────────────────────────────
Uses GPT-4o-mini as the actual AI analyst — students see real
alert triage, incident correlation, and threat intel summarization
from the model. Demonstrates automation bias risk with a human
review checkpoint.

Requires: pip install openai
API key:  export OPENAI_API_KEY=your-key-here
"""

import os, time, json, textwrap

RESET="\033[0m"; BOLD="\033[1m"; TEAL="\033[36m"; BLUE="\033[34m"
GREEN="\033[32m"; YELLOW="\033[33m"; RED="\033[31m"; GREY="\033[90m"

def banner(t): print(f"\n{BOLD}{TEAL}{'─'*66}\n  {t}\n{'─'*66}{RESET}")
def section(t): print(f"\n{BOLD}{BLUE}▶  {t}{RESET}")
def wrap(t, w=60): return "\n".join("     "+l for l in textwrap.wrap(t, w))

MODEL = "gpt-4o-mini"
client = None
try:
    from openai import OpenAI
    api_key = os.environ.get("OPENAI_API_KEY", "")
    if api_key:
        client = OpenAI(api_key=api_key)
        print(f"\n{GREEN}[AI]  Connected to {MODEL} — live SOC AI demo{RESET}")
    else:
        print(f"\n{YELLOW}[SIM] OPENAI_API_KEY not set — simulation mode{RESET}")
        print(f"      export OPENAI_API_KEY=your-key-here")
except ImportError:
    print(f"\n{YELLOW}[SIM] pip install openai to enable live mode{RESET}")

def call_ai(system, user, max_tokens=200, temperature=0.3):
    if client:
        try:
            r = client.chat.completions.create(
                model=MODEL,
                messages=[{"role":"system","content":system},
                          {"role":"user","content":user}],
                max_tokens=max_tokens, temperature=temperature)
            return r.choices[0].message.content.strip(), True
        except Exception as e:
            return f"[API error: {e}]", False
    return "[SIMULATION — set OPENAI_API_KEY for live response]", False

# ─────────────────────────────────────────────────────────────────────
banner("Episode 35 — AI in the SOC: Triage, Correlation, Investigation")

# ── Stage 1: Alert Triage ─────────────────────────────────────────────
section("Stage 1 — AI Alert Triage and Noise Filtering")

TRIAGE_SYSTEM = """You are a SOC AI triage assistant.
For each security alert, respond with EXACTLY this JSON:
{"severity":"CRITICAL|HIGH|MEDIUM|LOW","action":"ESCALATE|MONITOR|DISMISS","reason":"max 15 words","confidence":0.00-1.00}
No other text."""

ALERTS = [
    ("ALERT-001", "IDS", "Port scan from 203.0.113.45 — 5000 SYN packets, all ports, 30 sec"),
    ("ALERT-002", "EDR", "Scheduled task created by svchost.exe at 3:14 AM — runs powershell.exe -enc [base64]"),
    ("ALERT-003", "SIEM", "Failed login: admin account — 2 attempts in 5 minutes from corporate IP"),
    ("ALERT-004", "DLP", "Email with attachment sent to external domain by CFO account — normal business hours"),
    ("ALERT-005", "NDR", "DNS queries to randomhex.malware-cdn.ru — 200 requests in 60 seconds from 10.0.1.45"),
    ("ALERT-006", "WAF", "SQL injection attempt on /api/users?id=1' OR 1=1-- from 198.51.100.22"),
]

print(f"\n  {'Alert ID':<12} {'Source':<6} {'Severity':<10} {'Action':<12} {'Reason'}")
print(f"  {'─'*12} {'─'*6} {'─'*10} {'─'*12} {'─'*26}")

triage_results = {}
for alert_id, source, description in ALERTS:
    resp, live = call_ai(TRIAGE_SYSTEM, description, max_tokens=80)
    tag = f"{GREEN}★{RESET}" if live else f"{YELLOW}○{RESET}"
    try:
        d = json.loads(resp)
        sev = d.get("severity","?")
        act = d.get("action","?")
        reason = d.get("reason","")[:30]
        conf = d.get("confidence", 0)
        sev_col = RED if sev=="CRITICAL" else (YELLOW if sev in ("HIGH","MEDIUM") else GREY)
        act_col = RED if act=="ESCALATE" else (YELLOW if act=="MONITOR" else GREY)
    except:
        sev, act, reason, conf = "?", "?", resp[:30], 0
        sev_col = act_col = GREY
    triage_results[alert_id] = {"severity":sev,"action":act,"description":description,"confidence":conf}
    print(f"  {tag} {alert_id:<11} {source:<6} {sev_col}{sev:<10}{RESET} {act_col}{act:<12}{RESET} {GREY}{reason}{RESET}")
    time.sleep(0.3)

escalated = [aid for aid,r in triage_results.items() if r["action"]=="ESCALATE"]
print(f"\n  Escalated to analyst: {RED}{', '.join(escalated) if escalated else 'none'}{RESET}")
print(f"  AI processed {len(ALERTS)} alerts — analyst queue: {len(escalated)} incidents")

# ── Stage 2: Incident Correlation ─────────────────────────────────────
section("Stage 2 — AI Incident Correlation")

CORR_SYSTEM = """You are a SOC incident correlation analyst.
Given a set of security alerts, identify whether they form a coordinated attack pattern.
Respond with JSON: {"attack_campaign": true|false, "campaign_type":"string","kill_chain_stage":"string","affected_hosts":["list"],"recommendation":"max 20 words"}"""

escalated_descs = "\n".join(
    f"- {aid}: {triage_results[aid]['description']}"
    for aid in escalated
) if escalated else "- ALERT-001: Port scan\n- ALERT-002: Encoded PowerShell\n- ALERT-005: C2 DNS"

print(f"\n  Correlating {len(escalated)} escalated alerts...")
resp, live = call_ai(CORR_SYSTEM, f"Correlate these alerts:\n{escalated_descs}", max_tokens=150)
tag = f"{GREEN}[LIVE]{RESET}" if live else f"{YELLOW}[SIM]{RESET}"
try:
    d = json.loads(resp)
    camp = d.get("attack_campaign", False)
    print(f"\n  {tag} Correlation Result:")
    print(f"  Attack campaign detected: {RED+'YES' if camp else GREEN+'NO'}{RESET}")
    if camp:
        print(f"  Campaign type:     {YELLOW}{d.get('campaign_type','unknown')}{RESET}")
        print(f"  Kill chain stage:  {d.get('kill_chain_stage','unknown')}")
        print(f"  Affected hosts:    {', '.join(d.get('affected_hosts',[]))}")
    print(f"  Recommendation:    {d.get('recommendation','')}")
except:
    print(f"  {tag} {GREY}{resp[:120]}{RESET}")

# ── Stage 3: Threat Intel Summarization ───────────────────────────────
section("Stage 3 — Threat Intelligence Summarization")

INTEL_SYSTEM = """You are a threat intelligence analyst assistant.
Summarize the provided threat indicator into actionable SOC guidance.
Respond with JSON: {"indicator_type":"string","threat_actor":"string or unknown","severity":"HIGH|MEDIUM|LOW","detection_rules":["list of 2-3 detection strategies"],"recommended_action":"max 15 words"}"""

IOC = "Domain: randomhex.malware-cdn.ru — DNS query volume 200/min — associated with Emotet C2 infrastructure based on OSINT"

print(f"\n  IOC: {GREY}{IOC[:72]}{RESET}")
resp, live = call_ai(INTEL_SYSTEM, IOC, max_tokens=200)
tag = f"{GREEN}[LIVE]{RESET}" if live else f"{YELLOW}[SIM]{RESET}"
try:
    d = json.loads(resp)
    print(f"\n  {tag} Threat Intel Summary:")
    print(f"  Indicator type:     {d.get('indicator_type','')}")
    print(f"  Threat actor:       {YELLOW}{d.get('threat_actor','unknown')}{RESET}")
    sev = d.get('severity','?')
    print(f"  Severity:           {RED if sev=='HIGH' else YELLOW}{sev}{RESET}")
    print(f"  Detection rules:")
    for rule in d.get("detection_rules",[]):
        print(f"    {TEAL}•{RESET} {rule}")
    print(f"  Recommended action: {d.get('recommended_action','')}")
except:
    print(f"  {tag}\n{wrap(resp)}")

# ── Stage 4: Automation Bias Demo ─────────────────────────────────────
section("Stage 4 — Automation Bias Risk: HITL Checkpoint")

AMBIGUOUS_ALERT = "Admin account logged in from VPN IP 203.0.113.22 at 11:45 PM on Saturday — account is CFO"
resp, live = call_ai(TRIAGE_SYSTEM, AMBIGUOUS_ALERT, max_tokens=80)
tag = f"{GREEN}[LIVE]{RESET}" if live else f"{YELLOW}[SIM]{RESET}"

try:
    d = json.loads(resp)
    sev = d.get("severity","?")
    act = d.get("action","?")
    conf = d.get("confidence",0)
    print(f"\n  {BOLD}Alert:{RESET} {GREY}{AMBIGUOUS_ALERT}{RESET}")
    print(f"  {tag} AI verdict: {YELLOW}{act}{RESET} (severity: {sev}, confidence: {conf:.2f})")
    print(f"\n  {YELLOW}⚠ AUTOMATION BIAS RISK:{RESET}")
    print(f"  This is ambiguous — weekend CFO login via VPN could be:")
    print(f"    {GREEN}•{RESET} Legitimate: executive working late on critical deal")
    print(f"    {RED}•{RESET} Suspicious: credential compromise with weekend timing")
    print(f"\n  {BOLD}HITL CHECKPOINT — Human review required before action{RESET}")
    print(f"  AI confidence {conf:.2f} < 0.90 threshold → analyst must verify")
    print(f"  {GREY}Automation bias: do NOT act solely on AI recommendation here{RESET}")
except:
    print(f"  {tag} {resp[:100]}")

print(f"\n{BOLD}{TEAL}Exam Key Concepts — Episode 35{RESET}")
for c, n in [
    ("AI = triage layer",    "AI filters noise and routes — human analysts handle escalated incidents"),
    ("Correlation value",    "AI spots multi-alert campaign patterns humans miss in volume"),
    ("Automation bias",      "Humans over-trust AI verdicts — HITL checkpoints counter this"),
    ("Confidence threshold", "Low-confidence verdicts require human review regardless of verdict"),
]:
    print(f"  {TEAL}•{RESET}  {BOLD}{c:<26}{RESET}  {GREY}{n}{RESET}")

print(f"""
{BOLD}{'─'*66}
Try It — Student Exercises
{'─'*66}{RESET}
1. Add a false-positive alert (benign event) to ALERTS. Does AI
   correctly DISMISS it, or does it over-escalate?

2. Change the CFO alert to be clearly malicious. At what
   confidence level would you skip the HITL checkpoint?

3. Modify TRIAGE_SYSTEM to also output "false_positive_risk".
   How does the model estimate this for ALERT-003?
{GREY}SecAI+ | CY0-001 | Episode 35 | Model: {MODEL}{RESET}
""")
