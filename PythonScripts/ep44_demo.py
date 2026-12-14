#!/usr/bin/env python3
"""
SecAI+ CY0-001 | Episode 44 Demo
Reconnaissance and Automated Data Correlation
──────────────────────────────────────────────
Simulates AI-driven OSINT aggregation across source categories,
cross-source correlation to build an attack-ready target profile,
people intelligence aggregation for spear-phishing enablement,
supply chain mapping, and defensive attack surface management.
"""

import time
from dataclasses import dataclass, field
from typing import Optional

RESET  = "\033[0m";  BOLD   = "\033[1m"
TEAL   = "\033[36m"; BLUE   = "\033[34m"
GREEN  = "\033[32m"; YELLOW = "\033[33m"
RED    = "\033[31m"; GREY   = "\033[90m"

def banner(t):
    w = 68
    print(f"\n{BOLD}{TEAL}{'─'*w}\n  {t}\n{'─'*w}{RESET}")

def finding(label, severity, detail=""):
    colors = {"CRITICAL":RED,"HIGH":RED,"MEDIUM":YELLOW,"LOW":GREY,"INFO":BLUE}
    col = colors.get(severity, GREY)
    print(f"  {col}[{severity}]{RESET}  {label:<44}  {GREY}{detail}{RESET}")
    time.sleep(0.04)

def section(t):
    print(f"\n{BOLD}{BLUE}▶  {t}{RESET}")

TARGET_ORG = "TechCorp Industries (simulated target)"

banner(f"SecAI+  |  Episode 44  |  AI Reconnaissance Simulator\n  Target: {TARGET_ORG}")

# ─── 1. OSINT Source Aggregation ──────────────────────────────────────────
section("Module 1 — Multi-Source OSINT Aggregation")

OSINT_FINDINGS = {
    "cert_transparency": [
        {"asset": "dev.techcorp.example.com",     "risk": "MEDIUM", "note": "dev subdomain — possibly unpatched"},
        {"asset": "staging-api.techcorp.example.com","risk":"HIGH",  "note": "staging API with live data patterns"},
        {"asset": "admin.techcorp.example.com",   "risk": "HIGH",   "note": "admin panel resolvable externally"},
        {"asset": "legacy-vpn.techcorp.example.com","risk":"CRITICAL","note":"legacy VPN — check for known CVEs"},
    ],
    "github_osint": [
        {"asset": "AWS key in commit d4e8f2a (2024)",  "risk":"CRITICAL","note":"AKIAIOSFODNN7EXAMPLE in history"},
        {"asset": "Internal IP 10.0.100.0/24 in config","risk":"MEDIUM", "note":"network range in dev config file"},
        {"asset": "Tech stack: Django 4.0, Redis 7.0",  "risk":"LOW",    "note":"reveals patch-level targets"},
    ],
    "shodan_scan": [
        {"asset": "legacy-vpn.techcorp.example.com:443", "risk":"CRITICAL","note":"Cisco ASA 9.14 — CVE-2023-20269 unpatched"},
        {"asset": "dev.techcorp.example.com:8080",        "risk":"HIGH",   "note":"Tomcat admin exposed — default creds risk"},
        {"asset": "techcorp.example.com:80,443",           "risk":"LOW",    "note":"web server — nginx 1.24 current"},
    ],
    "job_postings": [
        {"asset": "SIEM: Splunk Enterprise 9.x",          "risk":"LOW",   "note":"reveals security tooling for evasion planning"},
        {"asset": "EDR: CrowdStrike Falcon",               "risk":"LOW",   "note":"adversary can test evasion techniques"},
        {"asset": "Cloud: AWS primary, GCP secondary",     "risk":"MEDIUM","note":"cloud attack surface identified"},
        {"asset": "Seeking: senior IAM engineer",          "risk":"MEDIUM","note":"signals IAM gaps or ongoing IAM project"},
    ],
    "dark_web": [
        {"asset": "12 credential sets from 2025 breach",   "risk":"CRITICAL","note":"active on BreachForums — may still be valid"},
        {"asset": "RDP access listing for dev.techcorp",   "risk":"CRITICAL","note":"threat actor claiming interior access for sale"},
    ],
}

total_findings = 0
for source, findings in OSINT_FINDINGS.items():
    print(f"\n  {BOLD}{TEAL}Source: {source.upper()}{RESET}")
    for f in findings:
        finding(f["asset"][:46], f["risk"], f["note"][:50])
        total_findings += 1

print(f"\n  {BOLD}Total OSINT findings: {total_findings}{RESET}")

# ─── 2. Cross-Source Correlation ──────────────────────────────────────────
section("Module 2 — AI Cross-Source Correlation (Attack Path Discovery)")

print(f"\n  {GREY}AI correlates across all sources to build unified exploitation roadmap:{RESET}\n")

CORRELATION_CHAINS = [
    {
        "chain_id": "CHAIN-001",
        "severity": "CRITICAL",
        "path": [
            "dark_web: valid credentials from 2025 breach still active",
            "cert_transparency: legacy-vpn.techcorp.example.com externally resolvable",
            "shodan: Cisco ASA 9.14 → CVE-2023-20269 unpatched",
            "→ ATTACK PATH: stolen creds + unpatched VPN = direct network entry",
        ],
    },
    {
        "chain_id": "CHAIN-002",
        "severity": "HIGH",
        "path": [
            "github: AWS key AKIAIOSFODNN7EXAMPLE in commit history",
            "job_posting: AWS primary cloud infrastructure confirmed",
            "cert_transparency: staging-api.techcorp.example.com externally accessible",
            "→ ATTACK PATH: leaked AWS key → staging environment compromise → pivot to prod",
        ],
    },
    {
        "chain_id": "CHAIN-003",
        "severity": "HIGH",
        "path": [
            "job_posting: SIEM = Splunk 9.x, EDR = CrowdStrike Falcon",
            "job_posting: IAM engineer role suggests identity governance gaps",
            "shodan: Tomcat admin on dev exposed",
            "→ ATTACK PATH: tool knowledge enables targeted evasion; IAM gap + dev exposure",
        ],
    },
]

for chain in CORRELATION_CHAINS:
    col = RED if chain["severity"] in ("CRITICAL","HIGH") else YELLOW
    print(f"  {col}[{chain['chain_id']} / {chain['severity']}]{RESET}")
    for step in chain["path"]:
        arrow = "  →" if step.startswith("→") else "    "
        print(f"  {arrow}  {TEAL if '→ ATTACK' in step else GREY}{step}{RESET}")
    print()
    time.sleep(0.08)

# ─── 3. People Intelligence for Spear-Phishing ───────────────────────────
section("Module 3 — People Intelligence Aggregation")

PERSONNEL_PROFILES = [
    {
        "name": "Sarah Chen", "role": "VP of Finance",
        "linkedin": "VP Finance — 12 years at TechCorp, ex-Goldman Sachs",
        "social": "Frequent travel posts: NY, London, Singapore",
        "github": None,
        "breach_data": "s.chen@techcorp: found in 2 breach databases",
        "spearphish_value": "HIGH",
        "spearphish_pretext": "Wire transfer authorization, invoice approval, travel expense",
    },
    {
        "name": "Mike Torres", "role": "Senior DevOps Engineer",
        "linkedin": "DevOps @ TechCorp — AWS, Kubernetes, Terraform",
        "social": "Tech conference speaker: KubeCon 2025",
        "github": "Public repos: internal CI/CD scripts (removed but archived)",
        "breach_data": None,
        "spearphish_value": "HIGH",
        "spearphish_pretext": "Fake AWS billing alert, GitHub security notification, infrastructure emergency",
    },
    {
        "name": "Amy Park", "role": "IT Helpdesk Level 1",
        "linkedin": "IT Support @ TechCorp",
        "social": None,
        "github": None,
        "breach_data": "a.park@techcorp: 1 breach database",
        "spearphish_value": "MEDIUM",
        "spearphish_pretext": "Password reset request, security training completion notice",
    },
]

for p in PERSONNEL_PROFILES:
    val_col = RED if p["spearphish_value"] == "HIGH" else YELLOW
    print(f"\n  {BOLD}{p['name']} — {p['role']}{RESET}")
    print(f"  {GREY}LinkedIn: {p['linkedin']}{RESET}")
    if p["github"]:  print(f"  {YELLOW}GitHub: {p['github']}{RESET}")
    if p["breach_data"]: print(f"  {RED}Breach: {p['breach_data']}{RESET}")
    print(f"  {val_col}Spearphish value: {p['spearphish_value']}{RESET}  "
          f"{GREY}Pretexts: {p['spearphish_pretext']}{RESET}")
    time.sleep(0.05)

# ─── 4. Defensive Attack Surface Management ────────────────────────────────
section("Module 4 — Defensive Countermeasures (Outside-In Assessment)")

print(f"\n  {BOLD}Applying same OSINT techniques defensively against own organization:{RESET}\n")

DEFENSIVE_ACTIONS = [
    ("Rotate AWS key AKIAIOSFODNN7EXAMPLE immediately",       "CRITICAL", "github_osint finding"),
    ("Patch legacy-vpn Cisco ASA — CVE-2023-20269",          "CRITICAL", "shodan + cert correlation"),
    ("Disable dev.techcorp.example.com port 8080 Tomcat admin","HIGH",   "shodan finding"),
    ("Rotate all credentials in 2025 breach dataset",         "CRITICAL", "dark_web finding"),
    ("Remove RDP access listing — investigate claimed access", "CRITICAL", "dark_web finding"),
    ("Move staging-api behind authentication",                 "HIGH",    "cert + github correlation"),
    ("Add tech stack language to job posting review policy",   "MEDIUM",  "information minimization"),
    ("Enable dark web monitoring for techcorp.example.com",   "HIGH",    "proactive threat intelligence"),
]

for action, priority, source in DEFENSIVE_ACTIONS:
    col = RED if priority == "CRITICAL" else (YELLOW if priority == "HIGH" else BLUE)
    print(f"  {col}[{priority}]{RESET}  {action:<50}  {GREY}source: {source}{RESET}")
    time.sleep(0.04)

banner("Exam Summary — Episode 44")
print(f"  OSINT sources: cert transparency, DNS, GitHub, job postings, Shodan, social media, dark web")
print(f"  AI-specific value: {TEAL}cross-source correlation{RESET} builds unified picture no single source reveals")
print(f"  People intel → spear-phishing: automated profiling directly enables targeted social engineering")
print(f"  Supply chain: recon extends to vendors/MSPs → less-defended entry to primary target")
print(f"  Three defenses: {GREEN}attack surface management + information minimization + dark web monitoring{RESET}")

print(f"""
{BOLD}{'─'*68}
Try It — Student Exercise
{'─'*68}{RESET}
1. Add a "supply_chain" OSINT source with findings about a managed
   service provider — what CHAIN would you build from this?

2. Add a new personnel profile for "CTO" with extensive GitHub history
   and no breach data — what spearphishing pretexts apply?

3. Implement a "dark web monitoring alert" that fires whenever
   OSINT_FINDINGS["dark_web"] contains CRITICAL findings.

4. Add information_minimization recommendations for each job posting
   finding — what specific language should be removed/changed?
{GREY}SecAI+ | CY0-001 | Episode 44{RESET}
""")
