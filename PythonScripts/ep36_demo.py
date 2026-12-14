#!/usr/bin/env python3
"""
SecAI+ CY0-001 | Episode 36 Demo
IDE, Browser, and CLI AI Plugins
──────────────────────────────────
Simulates the three plugin categories: IDE code vulnerability
scanning, browser plugin threat enrichment, CLI log parsing,
and MCP server interface governance audit.
"""

import re, time, json

RESET  = "\033[0m";  BOLD   = "\033[1m"
TEAL   = "\033[36m"; BLUE   = "\033[34m"
GREEN  = "\033[32m"; YELLOW = "\033[33m"
RED    = "\033[31m"; GREY   = "\033[90m"

def banner(t):
    print(f"\n{BOLD}{TEAL}{'─'*66}\n  {t}\n{'─'*66}{RESET}")

def result(label, status, detail=""):
    icons = {"VULN":f"{RED}[VULN]{RESET}", "SAFE":f"{GREEN}[SAFE]{RESET}",
             "WARN":f"{YELLOW}[WARN]{RESET}", "THREAT":f"{RED}[THREAT]{RESET}",
             "CLEAN":f"{GREEN}[CLEAN]{RESET}", "PASS":f"{GREEN}[PASS]{RESET}",
             "FAIL":f"{RED}[FAIL]{RESET}", "INFO":f"{BLUE}[INFO]{RESET}"}
    icon = icons.get(status, icons["INFO"])
    print(f"  {icon}  {label:<44}  {GREY}{detail}{RESET}")
    time.sleep(0.04)

def section(t):
    print(f"\n{BOLD}{BLUE}▶  {t} {RESET}")

banner("SecAI+  |  Episode 36  |  AI Plugin Simulation Suite")

# ─── IDE Plugin: Code Vulnerability Scanner ────────────────────────────────
section("IDE Plugin — Real-Time Code Vulnerability Analysis")

CODE_SAMPLES = [
    ("user_query.py",
     'query = "SELECT * FROM users WHERE id=" + user_input',
     "SQL injection", "CWE-89"),
    ("auth.py",
     'password = "admin123"  # hardcoded credential',
     "Hardcoded credential", "CWE-798"),
    ("crypto.py",
     'cipher = DES.new(key, DES.MODE_ECB)',
     "Weak cryptography (DES/ECB)", "CWE-327"),
    ("file_handler.py",
     'path = os.path.join(base_dir, user_input)',
     "Path traversal risk", "CWE-22"),
    ("api.py",
     'response = requests.get(url, verify=False)',
     "TLS verification disabled", "CWE-295"),
    ("utils.py",
     'result = hashlib.sha256(data).hexdigest()',
     None, None),
    ("config.py",
     'MAX_RETRIES = 3\nTIMEOUT = 30',
     None, None),
]

ide_findings = 0
for filename, code, vuln, cwe in CODE_SAMPLES:
    if vuln:
        ide_findings += 1
        result(f"{filename}: {vuln}", "VULN",
               f"{cwe}  code: '{code[:45]}'")
    else:
        result(f"{filename}", "SAFE", f"no issues detected  code: '{code[:40]}'")

print(f"\n  {BOLD}IDE Plugin Summary:{RESET} {RED}{ide_findings} vulnerabilities{RESET} "
      f"detected before commit — security shifted left")

# IDE governance check
print(f"\n  {BOLD}IDE Plugin Governance Check:{RESET}")
ide_config = {
    "cloud_connected":         True,
    "code_transmission_policy": "vendor_reviewed",  # risk!
    "network_isolated":        False,
    "approved_in_tool_registry": True,
    "sensitive_project":       True,
}
if ide_config["cloud_connected"] and ide_config["sensitive_project"] and not ide_config["network_isolated"]:
    result("Cloud-connected IDE plugin on sensitive project", "WARN",
           "proprietary code transmitted to vendor infrastructure — IP risk")
else:
    result("IDE plugin data governance", "PASS")

# ─── Browser Plugin: Threat Intelligence Enrichment ───────────────────────
section("Browser Plugin — Real-Time Threat Context")

THREAT_INTEL_DB = {
    "185.220.101.5":   {"reputation": "MALICIOUS", "type": "TOR exit node",       "campaigns": ["APT-X"]},
    "evil-domain.ru":  {"reputation": "MALICIOUS", "type": "C2 infrastructure",   "campaigns": ["BlackCat"]},
    "github.com":      {"reputation": "CLEAN",     "type": "legitimate platform",  "campaigns": []},
    "updates.corp.com":{"reputation": "CLEAN",     "type": "internal update server","campaigns": []},
    "dl-payloads.xyz": {"reputation": "MALICIOUS", "type": "malware distribution", "campaigns": ["TA505"]},
    "docs.python.org": {"reputation": "CLEAN",     "type": "official documentation","campaigns": []},
}

ANALYST_BROWSING = [
    ("185.220.101.5",    "Following up on firewall block log"),
    ("evil-domain.ru",   "DNS lookup from threat intel report"),
    ("github.com",       "Reviewing IOC script repository"),
    ("dl-payloads.xyz",  "Link in suspected phishing email"),
    ("docs.python.org",  "Reference for automation script"),
]

for url, context in ANALYST_BROWSING:
    intel = THREAT_INTEL_DB.get(url, {"reputation": "UNKNOWN", "type": "no data", "campaigns": []})
    rep = intel["reputation"]
    status = "THREAT" if rep == "MALICIOUS" else ("CLEAN" if rep == "CLEAN" else "WARN")
    result(f"URL: {url:<30}", status,
           f"context: {context[:30]}  type: {intel['type']}")

# ─── CLI Plugin: Log Parsing and Pattern Matching ─────────────────────────
section("CLI Plugin — Automated Log Parsing and Pattern Matching")

RAW_LOG_LINES = [
    "2026-03-17 09:14:22 AUTH  SUCCESS user=alice src=10.0.1.5",
    "2026-03-17 09:14:45 AUTH  FAILURE user=admin src=185.220.101.5",
    "2026-03-17 09:14:46 AUTH  FAILURE user=admin src=185.220.101.5",
    "2026-03-17 09:14:47 AUTH  FAILURE user=admin src=185.220.101.5",
    "2026-03-17 09:15:01 PROC  EXEC    cmd='powershell.exe -enc JAB...'  pid=4422",
    "2026-03-17 09:15:03 NET   CONN    dst=evil-domain.ru:443 pid=4422",
    "2026-03-17 09:16:00 FILE  CREATE  path='C:\\Temp\\svchost32.exe'",
    "2026-03-17 09:16:30 AUTH  SUCCESS user=bob  src=10.0.2.8",
]

CLI_PATTERNS = [
    ("Brute force",     r"FAILURE.*FAILURE.*FAILURE", "3+ consecutive auth failures"),
    ("Encoded PowerShell", r"powershell.*-enc\s+\S+", "base64-encoded PS execution"),
    ("C2 beacon",       r"CONN.*evil-domain\.ru",     "connection to known C2"),
    ("Suspicious file", r"CREATE.*\\Temp.*\.exe",     "executable dropped in Temp"),
]

print(f"  {GREY}Input: {len(RAW_LOG_LINES)} log lines{RESET}")
full_log = "\n".join(RAW_LOG_LINES)
cli_hits = 0
for pattern_name, regex, description in CLI_PATTERNS:
    if re.search(regex, full_log, re.IGNORECASE | re.DOTALL):
        cli_hits += 1
        result(f"Pattern: {pattern_name}", "THREAT", description)
    else:
        result(f"Pattern: {pattern_name}", "CLEAN", "not detected in log window")

print(f"\n  {BOLD}CLI Plugin Summary:{RESET} {RED}{cli_hits} patterns matched{RESET} "
      f"from {len(RAW_LOG_LINES)} log lines")

# ─── MCP Server Governance Audit ─────────────────────────────────────────
section("MCP Server — Interface Governance Audit")

MCP_CONFIG = {
    "server_name":    "secops-mcp-v2",
    "tools_exposed": ["siem_query", "ti_lookup", "ticket_create", "endpoint_isolate"],
    "authentication": "oauth2",
    "authorization":  "rbac_scoped",
    "audit_logging":  True,
    "tool_allowlist_enforced": True,
    "rate_limiting":  False,  # gap!
    "tls_enforced":   True,
}

print(f"  MCP server: {BOLD}{MCP_CONFIG['server_name']}{RESET}  "
      f"tools: {MCP_CONFIG['tools_exposed']}")

mcp_results = []
for check, expected, val in [
    ("Authentication",           True,  MCP_CONFIG["authentication"] != "none"),
    ("Authorization (RBAC)",     True,  MCP_CONFIG["authorization"] == "rbac_scoped"),
    ("Audit logging",            True,  MCP_CONFIG["audit_logging"]),
    ("Tool allowlist enforced",  True,  MCP_CONFIG["tool_allowlist_enforced"]),
    ("Rate limiting",            True,  MCP_CONFIG["rate_limiting"]),
    ("TLS enforced",             True,  MCP_CONFIG["tls_enforced"]),
]:
    status = "PASS" if val == expected else "FAIL"
    mcp_results.append(status)
    result(f"MCP: {check}", status,
           "compliant" if status == "PASS" else "GAP — governance requirement missing")

n_fail = mcp_results.count("FAIL")
print(f"\n  MCP governance: {RED if n_fail else GREEN}"
      f"{'INSUFFICIENT' if n_fail else 'COMPLIANT'} "
      f"({n_fail} gap(s)){RESET}")

print(f"\n{BOLD}{TEAL}Exam Key Concepts — Episode 36{RESET}")
for c, n in [
    ("IDE plugin function",  "Code vulnerability detection at point of creation — shifts security left"),
    ("IDE data risk",        "Cloud-connected = proprietary code transmitted to vendor infrastructure"),
    ("Browser plugin",       "Real-time threat context + safe browsing + reputation scoring inline"),
    ("CLI plugin",           "Log parsing + pattern matching + scripted investigation at command-line"),
    ("MCP servers",          "Expose security tool interfaces to AI agents — auth+authz+audit required"),
]:
    print(f"  {TEAL}•{RESET}  {BOLD}{c:<24}{RESET}  {GREY}{n}{RESET}")

print(f"""
{BOLD}{'─'*66}
Try It — Student Exercise
{'─'*66}{RESET}
1. Add a new code sample with  eval(user_input)  — does the IDE scanner
   flag it? Add a new CLI_PATTERNS entry to catch it.

2. Add "pastebin.com" to the browser threat intel DB as UNKNOWN and
   create a browsing session — observe the WARN classification.

3. Fix the MCP server: set rate_limiting = True and rerun — all checks pass.

4. Simulate a cloud-connected IDE plugin on a non-sensitive project
   by setting sensitive_project = False — governance check resolves.
{GREY}SecAI+ | CY0-001 | Episode 36{RESET}
""")
