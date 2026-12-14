#!/usr/bin/env python3
"""
SecAI+ CY0-001 | Episode 57 Demo
Corporate AI Policies and Data Governance
──────────────────────────────────────────
Simulates: sanctioned use register audit, private vs public
model data routing decisions, AI-specific data governance
checks across the model lifecycle, and policy compliance scoring.
"""

import re, time

RESET  = "\033[0m";  BOLD   = "\033[1m"
TEAL   = "\033[36m"; BLUE   = "\033[34m"
GREEN  = "\033[32m"; YELLOW = "\033[33m"
RED    = "\033[31m"; GREY   = "\033[90m"

def banner(t):
    print(f"\n{BOLD}{TEAL}{'─'*66}\n  {t}\n{'─'*66}{RESET}")

def check(label, status, detail=""):
    icons = {"PASS":f"{GREEN}[PASS]{RESET}", "FAIL":f"{RED}[FAIL]{RESET}",
             "WARN":f"{YELLOW}[WARN]{RESET}", "ROUTE":f"{TEAL}[ROUTE]{RESET}"}
    icon = icons.get(status, f"{BLUE}[INFO]{RESET}")
    print(f"  {icon}  {label:<44}  {GREY}{detail}{RESET}")
    time.sleep(0.04)

def section(t):
    print(f"\n{BOLD}{BLUE}▶  {t}{RESET}")

banner("SecAI+  |  Episode 57  |  Corporate AI Policies and Data Governance")

all_results = []
def record(label, status, detail=""):
    all_results.append(status)
    check(label, status, detail)

# ─── 1. Sanctioned Use Register ───────────────────────────────────────────
section("Sanctioned Use Register Audit")

SANCTIONED_REGISTER = [
    {"tool": "Enterprise AI Internal",   "sanctioned": True,  "max_data": "restricted", "use_cases": ["threat analysis","incident summary","compliance reporting"], "owner": "AI Security Officer"},
    {"tool": "Vendor AI SOC Platform",   "sanctioned": True,  "max_data": "confidential","use_cases": ["alert triage","vuln prioritization"], "owner": "SOC Manager"},
    {"tool": "Copilot for M365",         "sanctioned": True,  "max_data": "internal",    "use_cases": ["email drafting","meeting notes"], "owner": "IT Director"},
    {"tool": "ChatGPT Enterprise",       "sanctioned": False, "max_data": None,           "use_cases": [], "owner": None},  # not yet approved
    {"tool": "Custom Claims AI (internal)","sanctioned": True,"max_data": "restricted",  "use_cases": ["claims triage"], "owner": "Claims Director"},
]

approved_count = 0
for tool in SANCTIONED_REGISTER:
    ok = tool["sanctioned"]
    if ok: approved_count += 1
    record(f"Tool: {tool['tool'][:36]}", "PASS" if ok else "WARN",
           f"max_data={tool['max_data']}  owner={tool['owner']}" if ok else "PENDING APPROVAL — not in register")

print(f"\n  Register completeness: {approved_count}/{len(SANCTIONED_REGISTER)} tools sanctioned")
print(f"  {GREEN}Sanctioned use register exists{RESET} — audit baseline established")

# ─── 2. Private vs Public Model Routing ───────────────────────────────────
section("Private vs Public Model Data Routing Policy")

DATA_CLASSIFICATION = {
    "PII (customer names, SSNs, emails)":       "restricted",
    "PHI (medical records, diagnoses)":          "restricted",
    "Financial records (account data, trades)": "restricted",
    "Security incident details (IOCs, logs)":    "confidential",
    "Internal strategy documents":               "confidential",
    "Product roadmap information":               "confidential",
    "Employee meeting notes":                    "internal",
    "Public press releases":                     "public",
    "Marketing copy":                            "public",
}

ROUTING_POLICY = {
    "restricted":   "private_model_only",
    "confidential": "private_or_approved_vendor_with_DPA",
    "internal":     "approved_enterprise_tools_only",
    "public":       "any_approved_tool",
}

print(f"\n  {'Data Type':<42} {'Classification':<14} {'Required Routing'}")
print(f"  {'─'*42} {'─'*14} {'─'*28}")
for data_type, classification in DATA_CLASSIFICATION.items():
    routing = ROUTING_POLICY[classification]
    col = RED if classification == "restricted" else (YELLOW if classification == "confidential" else GREEN)
    print(f"  {col}{data_type:<42}{RESET} {col}{classification:<14}{RESET} {GREY}{routing}{RESET}")
    time.sleep(0.03)

# Violation check: did anyone route restricted data to public model?
ROUTING_VIOLATIONS = [
    {"user": "alice", "data": "customer PII", "classification": "restricted", "tool_used": "ChatGPT (consumer)", "tool_sanctioned": False},
    {"user": "bob",   "data": "meeting notes","classification": "internal",   "tool_used": "Enterprise AI",      "tool_sanctioned": True},
    {"user": "carol", "data": "PHI records",  "classification": "restricted", "tool_used": "Copilot M365",       "tool_sanctioned": True, "dpa_covers_phi": False},
]

print(f"\n  Routing violation check:")
for v in ROUTING_VIOLATIONS:
    required = ROUTING_POLICY[v["classification"]]
    if not v["tool_sanctioned"]:
        record(f"{v['user']}: {v['data'][:30]} → {v['tool_used'][:22]}", "FAIL",
               f"VIOLATION: {v['classification']} data to unsanctioned tool")
    elif v["classification"] == "restricted" and not v.get("dpa_covers_phi", True) and "M365" in v["tool_used"]:
        record(f"{v['user']}: {v['data'][:30]} → {v['tool_used'][:22]}", "FAIL",
               "VIOLATION: PHI to tool without PHI-covering DPA")
    else:
        record(f"{v['user']}: {v['data'][:30]} → {v['tool_used'][:22]}", "PASS",
               "routing compliant")

# ─── 3. Model Lifecycle Data Governance ───────────────────────────────────
section("Model Lifecycle Data Governance Audit")

LIFECYCLE_CONTROLS = {
    "PRE-TRAINING": {
        "Data classification before training": True,
        "Consent/license verification":        True,
        "PII minimization applied":             True,
        "Training data bias assessment":        False,  # gap
        "Third-party dataset license review":   False,  # gap
    },
    "TRAINING": {
        "Training environment isolated from prod": True,
        "Access controls on training data":        True,
        "Audit logging of data access":            True,
        "Model artifact access restricted":        True,
    },
    "DEPLOYMENT": {
        "Inference-time data handling policy":  True,
        "Output filtering configured":          False,  # gap
        "Data flow monitoring active":          True,
        "Cross-border flow compliance checked": False,  # gap
    },
    "RETIREMENT": {
        "Model artifact deletion/archive plan": False,  # no plan
        "Training data reconstruction prevention": True,
        "Retirement decision documented":        True,
    },
}

for stage, controls in LIFECYCLE_CONTROLS.items():
    passed = sum(1 for v in controls.values() if v)
    total = len(controls)
    stage_col = GREEN if passed == total else (YELLOW if passed >= total * 0.75 else RED)
    print(f"\n  {BOLD}{stage_col}{stage}{RESET}  ({passed}/{total})")
    for ctrl, ok in controls.items():
        record(f"  {ctrl[:46]}", "PASS" if ok else "FAIL",
               "in place" if ok else "GAP")

# ─── Summary ──────────────────────────────────────────────────────────────
banner("Corporate AI Policy Assessment Summary")
n_pass = all_results.count("PASS"); n_fail = all_results.count("FAIL")
print(f"  {GREEN}PASS{RESET} {n_pass}/{len(all_results)}  |  {RED}FAIL{RESET} {n_fail}/{len(all_results)}")
print(f"  Critical: routing violations detected (PII to unsanctioned tool + PHI without DPA)")
print(f"  Lifecycle gaps: training data bias assessment, output filtering, cross-border compliance, retirement plan")

print(f"""
{BOLD}{'─'*66}
Try It — Student Exercise
{'─'*66}{RESET}
1. Add ChatGPT Enterprise to SANCTIONED_REGISTER as approved — does
   alice's routing violation resolve? What conditions must be met?

2. Add DPA coverage for PHI to Copilot M365 (dpa_covers_phi=True)
   — does carol's violation resolve?

3. Add training data bias assessment and third-party license review
   to PRE-TRAINING as True — recalculate lifecycle score.

4. Create a new data type "AI model weights" with classification
   "restricted" — what routing policy applies? What retirement control?
{GREY}SecAI+ | CY0-001 | Episode 57{RESET}
""")
