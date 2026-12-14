#!/usr/bin/env python3
"""
SecAI+ CY0-001 | Episode 58 Demo
Third-Party AI and Data Sovereignty
─────────────────────────────────────
Simulates: AI vendor evaluation scoring, contract provision
audit, data sovereignty jurisdiction mapping, GDPR transfer
mechanism selection, and AI supply chain BOM analysis.
"""

import time

RESET  = "\033[0m";  BOLD   = "\033[1m"
TEAL   = "\033[36m"; BLUE   = "\033[34m"
GREEN  = "\033[32m"; YELLOW = "\033[33m"
RED    = "\033[31m"; GREY   = "\033[90m"

def banner(t):
    print(f"\n{BOLD}{TEAL}{'─'*68}\n  {t}\n{'─'*68}{RESET}")

def check(label, status, detail=""):
    icons = {"PASS":f"{GREEN}[PASS]{RESET}", "FAIL":f"{RED}[FAIL]{RESET}",
             "WARN":f"{YELLOW}[WARN]{RESET}"}
    icon = icons.get(status, f"{BLUE}[INFO]{RESET}")
    print(f"  {icon}  {label:<46}  {GREY}{detail}{RESET}")
    time.sleep(0.04)

def section(t):
    print(f"\n{BOLD}{BLUE}▶  {t}{RESET}")

banner("SecAI+  |  Episode 58  |  Third-Party AI and Data Sovereignty")

all_results = []
def record(label, status, detail=""):
    all_results.append(status)
    check(label, status, detail)

# ─── 1. AI Vendor Evaluation ──────────────────────────────────────────────
section("Module 1 — AI Vendor Evaluation Scoring")

VENDORS = [
    {
        "name": "VendorAlpha AI SOC Platform",
        "security_cert": "SOC 2 Type II + ISO 27001",
        "data_handling": {"retention_policy": True, "no_training_use": True, "data_residency_EU": True, "access_controls": True},
        "model_transparency": {"training_data_summary": True, "eval_methodology": True, "known_limitations_doc": True},
        "bias_disclosure": {"fairness_assessment": True, "limitations_disclosed": True},
        "ai_incident_response": {"defined_process": True, "notification_sla": "24h", "model_change_notification": True},
    },
    {
        "name": "VendorBeta GenAI API",
        "security_cert": "SOC 2 Type I",
        "data_handling": {"retention_policy": True, "no_training_use": False, "data_residency_EU": False, "access_controls": True},
        "model_transparency": {"training_data_summary": False, "eval_methodology": False, "known_limitations_doc": True},
        "bias_disclosure": {"fairness_assessment": False, "limitations_disclosed": False},
        "ai_incident_response": {"defined_process": False, "notification_sla": None, "model_change_notification": False},
    },
]

for vendor in VENDORS:
    print(f"\n  {BOLD}{vendor['name']}{RESET}  Cert: {vendor['security_cert']}")
    scores = []
    # Data handling
    for key, val in vendor["data_handling"].items():
        scores.append(val)
        record(f"  Data: {key.replace('_',' ')}", "PASS" if val else "FAIL")
    # Model transparency
    for key, val in vendor["model_transparency"].items():
        scores.append(val)
        record(f"  Transparency: {key.replace('_',' ')}", "PASS" if val else "FAIL")
    # Bias disclosure
    for key, val in vendor["bias_disclosure"].items():
        scores.append(val)
        record(f"  Bias: {key.replace('_',' ')}", "PASS" if val else "FAIL")
    # AI incident response
    for key, val in vendor["ai_incident_response"].items():
        if key == "notification_sla": continue
        scores.append(bool(val))
        record(f"  AI IR: {key.replace('_',' ')}", "PASS" if val else "FAIL")

    total_score = sum(1 for s in scores if s) / len(scores) * 100
    col = GREEN if total_score >= 80 else (YELLOW if total_score >= 60 else RED)
    print(f"  Vendor score: {col}{total_score:.0f}%{RESET}  "
          f"{'→ APPROVED for use' if total_score>=80 else '→ CONDITIONAL' if total_score>=60 else '→ REJECTED'}")

# ─── 2. Contract Provision Audit ─────────────────────────────────────────
section("Module 2 — AI Contract Provision Audit")

CONTRACT_VENDORALPHA = {
    "DPA — AI training data restrictions":        True,
    "DPA — Data retention and deletion":          True,
    "DPA — Breach notification obligations":       True,
    "DPA — Jurisdictional data processing commitments": True,
    "SLA — AI incident response times":           True,
    "SLA — Model change notification (pre-deploy)": True,
    "SLA — Significant behavior change notification": True,
    "Audit rights — Verify AI governance practices": False,  # gap!
}

CONTRACT_VENDORBETA = {
    "DPA — AI training data restrictions":        False,  # vendor USES data for training!
    "DPA — Data retention and deletion":          True,
    "DPA — Breach notification obligations":       False,
    "DPA — Jurisdictional data processing commitments": False,
    "SLA — AI incident response times":           False,
    "SLA — Model change notification (pre-deploy)": False,
    "SLA — Significant behavior change notification": False,
    "Audit rights — Verify AI governance practices": False,
}

for vendor_name, contract in [("VendorAlpha", CONTRACT_VENDORALPHA), ("VendorBeta", CONTRACT_VENDORBETA)]:
    passed = sum(1 for v in contract.values() if v)
    print(f"\n  {BOLD}{vendor_name} Contract ({passed}/{len(contract)} provisions){RESET}")
    for provision, ok in contract.items():
        record(f"  {provision[:48]}", "PASS" if ok else "FAIL",
               "in contract" if ok else "MISSING")

# ─── 3. Data Sovereignty Jurisdiction Map ─────────────────────────────────
section("Module 3 — Data Sovereignty Jurisdiction Assessment")

INFERENCE_REQUESTS = [
    {"user_location": "Germany (EU)", "data_type": "customer PII", "vendor_servers": "US", "mechanism_needed": "SCC or adequacy decision"},
    {"user_location": "UK (post-Brexit)","data_type": "employee data", "vendor_servers": "EU", "mechanism_needed": "UK adequacy decision"},
    {"user_location": "US",           "data_type": "financial records", "vendor_servers": "US", "mechanism_needed": "none — same jurisdiction"},
    {"user_location": "Germany (EU)", "data_type": "internal documents","vendor_servers": "EU","mechanism_needed": "none — within EU"},
    {"user_location": "Japan",        "data_type": "customer PII",      "vendor_servers": "US","mechanism_needed": "Japan APPI + SCCs"},
]

GDPR_MECHANISMS = {
    "SCC or adequacy decision":  "Standard Contractual Clauses (SCCs) or EU adequacy decision in place",
    "UK adequacy decision":      "UK-EU adequacy decision — data flows permitted",
    "none — same jurisdiction":  "No transfer — same legal jurisdiction, no mechanism required",
    "none — within EU":          "Intra-EU transfer — no international transfer mechanism required",
    "Japan APPI + SCCs":         "Japan has EU adequacy decision — SCCs may still be needed for US leg",
}

print(f"\n  {'User Location':<22} {'Data Type':<22} {'Vendor Servers':<14} {'Mechanism Required'}")
print(f"  {'─'*22} {'─'*22} {'─'*14} {'─'*30}")
for req in INFERENCE_REQUESTS:
    mechanism = req["mechanism_needed"]
    needs_action = "none" not in mechanism
    col = RED if needs_action and "SCC" in mechanism else (YELLOW if needs_action else GREEN)
    print(f"  {req['user_location']:<22} {req['data_type']:<22} "
          f"{req['vendor_servers']:<14} {col}{mechanism}{RESET}")
    time.sleep(0.03)

# ─── 4. AI Bill of Materials ──────────────────────────────────────────────
section("Module 4 — AI Bill of Materials (AI BOM)")

AI_BOM = [
    {"layer": "Foundation model",  "component": "GPT-4o (Azure OpenAI)",           "provider": "Microsoft/OpenAI","risk": "HIGH", "governed": True},
    {"layer": "Foundation model",  "component": "Embedding model (text-ada-002)",   "provider": "OpenAI",          "risk": "MEDIUM","governed": True},
    {"layer": "Training data",     "component": "Internal incident corpus 2020-2026","provider": "Internal",       "risk": "HIGH", "governed": True},
    {"layer": "Training data",     "component": "Commercial threat intel feed",      "provider": "ThreatVendor Inc","risk": "HIGH", "governed": False},  # license not reviewed!
    {"layer": "Infrastructure",    "component": "Azure AI Services",                 "provider": "Microsoft",       "risk": "MEDIUM","governed": True},
    {"layer": "Component library", "component": "LangChain v0.2",                   "provider": "LangChain AI",    "risk": "MEDIUM","governed": False},  # not reviewed
    {"layer": "Component library", "component": "FAISS vector index",               "provider": "Meta (open source)","risk": "LOW", "governed": True},
]

print(f"\n  {'Layer':<18} {'Component':<38} {'Risk':<8} {'Governed'}")
print(f"  {'─'*18} {'─'*38} {'─'*8} {'─'*8}")
ungoverned = []
for item in AI_BOM:
    col = RED if not item["governed"] else (GREEN if item["risk"]=="LOW" else (YELLOW if item["risk"]=="MEDIUM" else GREEN))
    print(f"  {item['layer']:<18} {item['component']:<38} "
          f"{item['risk']:<8} {col}{'YES' if item['governed'] else 'NO — GAP'}{RESET}")
    if not item["governed"]:
        ungoverned.append(item)
    time.sleep(0.03)

print(f"\n  {RED}Ungoverned AI BOM components: {len(ungoverned)}{RESET}")
for u in ungoverned:
    print(f"  {RED}→{RESET} {u['component']} ({u['provider']}) — {u['risk']} risk, not governed")

banner("Episode 58 Summary")
n_pass = all_results.count("PASS"); n_fail = all_results.count("FAIL")
print(f"  Vendor evaluation: VendorAlpha {GREEN}APPROVED{RESET} | VendorBeta {RED}REJECTED{RESET}")
print(f"  Contract gaps: {RED}VendorBeta has 6/8 provisions missing{RESET}")
print(f"  Data sovereignty: 3 of 5 flows require transfer mechanisms")
print(f"  AI BOM: {RED}{len(ungoverned)} ungoverned components{RESET} require license review")

print(f"""
{BOLD}{'─'*68}
Try It — Student Exercise
{'─'*68}{RESET}
1. Fix VendorBeta: update no_training_use=True and add model change
   notification — what score does VendorBeta reach?

2. Add VendorBeta's missing contract provisions — at what point
   does the contract become adequate for use?

3. Add a new BOM entry for "Hugging Face transformers library" as
   a component layer — govern it and observe BOM completeness improve.

4. Map a new inference request: "Brazil (LGPD)" → "US servers" with
   "sensitive health data" — what sovereignty mechanism is required?
{GREY}SecAI+ | CY0-001 | Episode 58{RESET}
""")
