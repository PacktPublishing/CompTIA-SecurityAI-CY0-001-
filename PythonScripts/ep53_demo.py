#!/usr/bin/env python3
"""
SecAI+ CY0-001 | Episode 53 Demo
Shadow AI and Unsanctioned Deployments
────────────────────────────────────────
Simulates: shadow AI discovery across employees, risk scoring
of discovered tools, DLP-style sensitive data detection in
AI submissions, governance response workflow, and compliance gap
assessment from shadow AI usage.
"""

import re, time
from dataclasses import dataclass, field

RESET  = "\033[0m";  BOLD   = "\033[1m"
TEAL   = "\033[36m"; BLUE   = "\033[34m"
GREEN  = "\033[32m"; YELLOW = "\033[33m"
RED    = "\033[31m"; GREY   = "\033[90m"

def banner(t):
    print(f"\n{BOLD}{TEAL}{'─'*68}\n  {t}\n{'─'*68}{RESET}")

def show(label, status, detail=""):
    icons = {"SHADOW":f"{RED}[SHADOW]{RESET}", "APPROVED":f"{GREEN}[APPROVED]{RESET}",
             "RISK":f"{YELLOW}[RISK]{RESET}", "PASS":f"{GREEN}[PASS]{RESET}",
             "FAIL":f"{RED}[FAIL]{RESET}", "WARN":f"{YELLOW}[WARN]{RESET}"}
    icon = icons.get(status, f"{BLUE}[INFO]{RESET}")
    print(f"  {icon}  {label:<46}  {GREY}{detail}{RESET}")
    time.sleep(0.04)

def section(t):
    print(f"\n{BOLD}{BLUE}▶  {t}{RESET}")

banner("SecAI+  |  Episode 53  |  Shadow AI Discovery and Governance")

# ─── 1. AI Tool Discovery ─────────────────────────────────────────────────
section("Module 1 — AI Tool Discovery Scan")

APPROVED_TOOLS = {"enterprise_ai_internal", "vendor_ai_soc", "copilot_for_m365"}

DISCOVERED_TOOLS = [
    {"user": "alice",  "tool": "ChatGPT (consumer)", "domain": "chat.openai.com",      "approved": False, "data_submitted": "incident_report_Q1.docx"},
    {"user": "bob",    "tool": "Claude.ai (consumer)","domain": "claude.ai",            "approved": False, "data_submitted": "customer_pii_analysis.csv"},
    {"user": "carol",  "tool": "Copilot for M365",   "domain": "microsoft365.com",     "approved": True,  "data_submitted": "meeting_notes.txt"},
    {"user": "dave",   "tool": "Perplexity AI",       "domain": "perplexity.ai",        "approved": False, "data_submitted": "threat_intel_classified.pdf"},
    {"user": "eve",    "tool": "Enterprise AI",       "domain": "internal.corp.ai",     "approved": True,  "data_submitted": "alert_summary.txt"},
    {"user": "frank",  "tool": "Midjourney (via API)","domain": "api.midjourney.com",   "approved": False, "data_submitted": "None"},
    {"user": "grace",  "tool": "Gemini Advanced",    "domain": "gemini.google.com",    "approved": False, "data_submitted": "financials_Q4_restricted.xlsx"},
]

shadow_count = 0
for entry in DISCOVERED_TOOLS:
    is_shadow = not entry["approved"]
    if is_shadow: shadow_count += 1
    status = "APPROVED" if entry["approved"] else "SHADOW"
    show(f"{entry['user']:<8} → {entry['tool']}", status,
         f"data: {entry['data_submitted']}")

print(f"\n  Shadow AI tools discovered: {RED}{shadow_count}/{len(DISCOVERED_TOOLS)}{RESET}")

# ─── 2. Risk Scoring of Shadow Tools ─────────────────────────────────────
section("Module 2 — Shadow AI Risk Scoring")

SENSITIVE_PATTERNS = [
    (r"pii|customer|personal",         "PII/Customer Data",  "CRITICAL"),
    (r"classified|restricted|secret",  "Classified Content", "CRITICAL"),
    (r"financial|financials|Q[0-9]",   "Financial Data",     "HIGH"),
    (r"incident|threat_intel|ioc",     "Security Intel",     "HIGH"),
    (r"meeting|notes|summary",         "Internal Comms",     "MEDIUM"),
    (r"None",                          "No data submitted",  "LOW"),
]

def classify_data_risk(filename: str) -> tuple[str, str]:
    for pattern, category, risk_level in SENSITIVE_PATTERNS:
        if re.search(pattern, filename, re.IGNORECASE):
            return category, risk_level
    return "Unknown Content", "MEDIUM"

print(f"\n  Shadow tool risk assessment:\n")
high_risk_events = []
for entry in DISCOVERED_TOOLS:
    if entry["approved"]: continue
    category, risk_level = classify_data_risk(entry["data_submitted"])
    col = RED if risk_level in ("CRITICAL","HIGH") else YELLOW
    print(f"  {col}[{risk_level}]{RESET}  {entry['user']} submitted '{entry['data_submitted']}'")
    print(f"         to {entry['tool']} — Category: {category}")
    if risk_level in ("CRITICAL","HIGH"):
        high_risk_events.append(entry)
    time.sleep(0.04)

print(f"\n  {RED}High/Critical risk shadow AI events: {len(high_risk_events)}{RESET}")

# ─── 3. DLP Simulation ────────────────────────────────────────────────────
section("Module 3 — DLP: Sensitive Data Flow Detection")

DLP_PATTERNS = [
    (r"\b\d{3}-\d{2}-\d{4}\b",                    "SSN pattern",        "CRITICAL"),
    (r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b","Email address",      "HIGH"),
    (r"(?i)password\s*[:=]\s*\S+",                 "Credential",         "CRITICAL"),
    (r"(?i)(restricted|classified|top.?secret)",   "Classification mark","CRITICAL"),
    (r"\$\d{1,3}(,\d{3})+",                        "Financial amount",   "HIGH"),
]

SAMPLE_SUBMISSIONS = [
    {"user": "bob", "content": "Analyze customer John Smith SSN 123-45-6789 email john@corp.com transaction patterns"},
    {"user": "dave","content": "Translate this classified threat report about APT29 targeting restricted infrastructure"},
    {"user": "grace","content": "Review Q4 financials: revenue $4,250,000 profit $850,000 for board presentation"},
    {"user": "alice","content": "Summarize our Q1 incident response — three phishing events detected in marketing"},
]

print(f"\n  Scanning submissions to shadow AI tools for sensitive content:\n")
for sub in SAMPLE_SUBMISSIONS:
    matches = []
    for pat, label, risk_level in DLP_PATTERNS:
        if re.search(pat, sub["content"], re.IGNORECASE):
            matches.append((label, risk_level))
    if matches:
        worst = "CRITICAL" if any(r=="CRITICAL" for _,r in matches) else "HIGH"
        print(f"  {RED}[BLOCKED — DLP]{RESET}  {sub['user']}: '{sub['content'][:55]}...'")
        for label, rl in matches:
            print(f"    {YELLOW}→ {label} detected ({rl}){RESET}")
    else:
        print(f"  {GREEN}[ALLOWED]{RESET}  {sub['user']}: '{sub['content'][:60]}'")
    time.sleep(0.04)

# ─── 4. Governance Response Workflow ──────────────────────────────────────
section("Module 4 — Governance Response Workflow")

print(f"\n  {BOLD}Immediate response for high/critical shadow AI events:{RESET}\n")

RESPONSE_STEPS = [
    ("Notify affected users of shadow AI policy violation",   "immediate", True),
    ("Assess data exposure with affected vendors",            "24h",       True),
    ("Contact vendors for data deletion confirmation",        "48h",       False),  # pending
    ("Review for regulatory notification requirements",       "72h",       True),
    ("Launch amnesty program for broader shadow AI disclosure","1 week",   True),
    ("Fast-track approval process for high-demand tools",     "1 month",  False),  # not started
    ("Publish curated approved AI tool library",              "1 month",  False),
]

for step, timeline, done in RESPONSE_STEPS:
    col = GREEN if done else RED
    print(f"  {col}{'[DONE]' if done else '[OPEN]'}{RESET}  [{timeline}]  {step}")
    time.sleep(0.03)

# ─── 5. Shadow AI Governance Maturity ─────────────────────────────────────
section("Module 5 — Shadow AI Governance Assessment")

GOV_CONTROLS = {
    "Approved AI tool registry exists":           True,
    "AI acceptable use policy published":          True,
    "Fast-track approval process (<48h)":          False,  # gap — approval takes 3 weeks
    "Curated approved tool library available":     False,
    "Network monitoring for AI domains active":    True,
    "DLP rules for AI service domains configured": True,
    "Employee AI literacy training completed":     False,
    "Amnesty program communicated":                False,
    "Executive sponsorship of AI governance":      True,
}

pass_count = 0
for label, ok in GOV_CONTROLS.items():
    if ok: pass_count += 1
    show(label[:52], "PASS" if ok else "FAIL",
         "in place" if ok else "GAP")

friction_score = pass_count / len(GOV_CONTROLS) * 100
print(f"\n  Governance completeness: {GREEN if friction_score>=70 else RED}{friction_score:.0f}%{RESET}")
print(f"  Key gap: Fast-track approval MISSING — slow process DRIVES shadow AI adoption")
print(f"  {YELLOW}Enforcement-only without access improvement will push shadow AI underground{RESET}")

print(f"""
{BOLD}{'─'*68}
Try It — Student Exercise
{'─'*68}{RESET}
1. Add "fast_track_approval=True" and "approved_tool_library=True" —
   observe friction score rise and governance improvement.

2. Add a new employee "ivan" using "Grammarly (AI-enhanced)" — is this
   shadow AI? Should it be? What risk category applies?

3. Implement a procurement detection check: scan DISCOVERED_TOOLS for
   tools with monthly subscription fees that appear in expense reports.

4. Create an amnesty scenario where "dave" discloses shadow use of
   a classified-data-handling AI — design the remediation workflow.
{GREY}SecAI+ | CY0-001 | Episode 53{RESET}
""")
