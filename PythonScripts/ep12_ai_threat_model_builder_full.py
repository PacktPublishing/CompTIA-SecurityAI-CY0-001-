"""
ai_threat_model_builder.py  (Episode 15 — full threat model builder)
SecAI+ Episode 15 — Building an AI Threat Model

CONCEPT: Produces a complete documented threat model from a system
description, applying OWASP and ATLAS catalogs, risk scoring,
and generating documentation artifacts.

REQUIREMENTS: Python 3.10+ | No external libraries
RUN: python ai_threat_model_builder.py
"""
import time, sys

GREEN="\033[92m"; CYAN="\033[96m"; YELLOW="\033[93m"; RED="\033[91m"
BOLD="\033[1m"; RESET="\033[0m"; MAGENTA="\033[95m"; BLUE="\033[94m"

SYSTEM = {
    "name":            "SecOps AI Triage Assistant",
    "function":        "Security alert triage, threat summarization, incident classification",
    "data_sources":    ["public threat intel feeds", "internal incident history"],
    "interfaces":      ["internal web UI", "REST API (authenticated)"],
    "integrations":    ["SIEM", "ticketing_system"],
    "human_approval":  False,
    "rag_enabled":     True,
    "fine_tuned":      True,
    "consequence":     "Misclassified alerts could suppress genuine threats or escalate false positives to IR teams",
    "risk_appetite":   "LOW",  # org will not accept HIGH risks without mitigation
}

RISK_SCORE = {"HIGH":3,"MEDIUM":2,"LOW":1}
RISK_COLOR  = {"CRITICAL":RED,"HIGH":RED,"MEDIUM":YELLOW,"LOW":GREEN}

THREATS = [
    # (surface, threat_name, owasp, atlas_ref, likelihood, impact, condition, consequence, asset, control)
    ("Data",       "External training data poisoning",     "LLM03","AML.T0020","HIGH",  "HIGH",
     "public threat intel feeds ingested without validation",
     "model behavior corrupted before deployment",
     "model integrity",
     "Dataset provenance verification + integrity hashing"),
    ("Data",       "Fine-tune leakage via inversion",      "LLM06","AML.T0024","MEDIUM","HIGH",
     "internal incident data used in fine-tuning",
     "sensitive incident details reconstructed via model inversion",
     "data confidentiality",
     "Data minimization + differential privacy in fine-tuning"),
    ("Data",       "RAG store poisoning",                  "LLM01","AML.T0051","HIGH",  "HIGH",
     "RAG knowledge base accessible to internal users",
     "malicious content retrieved and injected into model context",
     "model integrity + outputs",
     "Access control + content validation on RAG ingestion"),
    ("Model",      "Model extraction via API",             "LLM10","AML.T0005","MEDIUM","MEDIUM",
     "authenticated REST API exposed to internal users",
     "proprietary triage logic replicated by insider",
     "intellectual property",
     "Rate limiting + query pattern monitoring"),
    ("Interface",  "Direct prompt injection",              "LLM01","AML.T0051","HIGH",  "HIGH",
     "free-text input accepted from authenticated users",
     "system prompt overridden; triage logic bypassed",
     "model behavior + outputs",
     "Template enforcement + injection detection"),
    ("Interface",  "Overreliance on triage output",        "LLM09","N/A",      "HIGH",  "HIGH",
     "no confidence threshold enforcement",
     "low-confidence triage accepted without human review",
     "operational decision quality",
     "Confidence thresholds + mandatory review for P1/P2 alerts"),
    ("Integration","Excessive agency via ticketing",       "LLM08","AML.T0052","HIGH",  "HIGH",
     "model can create/modify tickets without human approval",
     "injected prompt triggers unauthorized ticket modification",
     "system integrity",
     "Human approval required before ticket write operations"),
    ("Integration","Indirect injection via SIEM",          "LLM01","AML.T0051","HIGH",  "MEDIUM",
     "SIEM query results injected into model context unlabeled",
     "attacker-controlled log content redirects model behavior",
     "model behavior",
     "Label retrieved content as untrusted + output validation"),
]

def risk_tier(l, i):
    s = RISK_SCORE[l] * RISK_SCORE[i]
    if s >= 9: return "CRITICAL", RED
    if s >= 6: return "HIGH",     RED
    if s >= 4: return "MEDIUM",   YELLOW
    return "LOW", GREEN

def run():
    print(f"\n{CYAN}{'═'*70}{RESET}")
    print(f"{BOLD}{CYAN}  SecAI+ Ep15 — AI Threat Model Builder{RESET}")
    print(f"{CYAN}{'═'*70}{RESET}\n")

    # Step 1 — System description
    print(f"  {BOLD}{CYAN}STEP 1: SYSTEM DESCRIPTION{RESET}\n")
    for k,v in SYSTEM.items():
        val = ", ".join(v) if isinstance(v,list) else str(v)
        color = RED if (k=="human_approval" and not SYSTEM["human_approval"]) else RESET
        print(f"  {BOLD}{k:<20}{RESET} {color}{val}{RESET}")
    print()
    time.sleep(0.5)

    # Step 2-3 — Threat identification
    print(f"  {BOLD}{CYAN}STEPS 2–3: DECOMPOSITION & THREAT IDENTIFICATION{RESET}\n")
    for surface in ["Data","Model","Interface","Integration"]:
        sc = {"Data":BLUE,"Model":MAGENTA,"Interface":YELLOW,"Integration":RED}[surface]
        st = [(n,o,a,l,i,c,co,as_,ctrl) for s,n,o,a,l,i,c,co,as_,ctrl in THREATS if s==surface]
        print(f"  {sc}{BOLD}▌ {surface} Layer — {len(st)} threat(s){RESET}")
        for name,owasp,atlas,l,i,cond,cons,asset,ctrl in st:
            tier, tc = risk_tier(l,i)
            print(f"    {tc}[{tier}]{RESET}  {name}  ({CYAN}{owasp}{RESET})")
            time.sleep(0.1)
        print()

    # Step 4 — Prioritized register
    print(f"  {BOLD}{CYAN}STEP 4: RISK REGISTER — sorted by priority{RESET}\n")
    scored = sorted(
        [(RISK_SCORE[l]*RISK_SCORE[i], surf, name, owasp, l, i, cond, cons, asset, ctrl)
         for surf,name,owasp,_,l,i,cond,cons,asset,ctrl in THREATS],
        reverse=True
    )
    print(f"  {'#':<3} {'Tier':<10} {'Surface':<12} {'Threat'}")
    print(f"  {'─'*65}")
    for rank,(s,surf,name,owasp,l,i,cond,cons,asset,ctrl) in enumerate(scored,1):
        tier,tc = risk_tier(l,i)
        print(f"  {rank:<3} {tc}{tier:<10}{RESET} {surf:<12} {name}")
        time.sleep(0.06)

    # Step 5 — Risk statements for top 3
    print(f"\n  {BOLD}{CYAN}STEP 5: RISK STATEMENTS (Top 3){RESET}\n")
    for _,surf,name,owasp,l,i,cond,cons,asset,ctrl in scored[:3]:
        tier,tc = risk_tier(l,i)
        print(f"  {tc}{BOLD}[{tier}]{RESET}  {name}")
        print(f"  {BOLD}Condition:{RESET}   If {cond},")
        print(f"  {BOLD}Consequence:{RESET} then {cons},")
        print(f"  {BOLD}Asset:{RESET}       affecting {asset}.")
        print(f"  {BOLD}Control:{RESET}     {GREEN}{ctrl}{RESET}\n")
        time.sleep(0.15)

    # Step 6 — Governance thresholds
    print(f"  {BOLD}{CYAN}STEP 6: GOVERNANCE THRESHOLDS{RESET}\n")
    print(f"  Risk appetite:       {SYSTEM['risk_appetite']} — all HIGH risks require mitigation before deployment")
    print(f"  Automation boundary: {YELLOW}Model may classify alerts but NOT modify tickets without human approval{RESET}")
    print(f"  Escalation trigger:  Confidence < 85% → route to human analyst")
    print(f"  Retraining trigger:  Drift detection Δ > 5% on F1 score")
    print(f"  Review cycle:        Quarterly threat model review + after any retraining event")

    # Documentation artifacts
    print(f"\n  {BOLD}{CYAN}DOCUMENTATION ARTIFACTS GENERATED:{RESET}\n")
    artifacts = [
        ("AI Risk Register",    f"{len(THREATS)} threats documented with owners and review dates"),
        ("Model Card",          "Use case, limitations, validation results, known failure modes"),
        ("Dataset Documentation","Provenance, preprocessing steps, integrity controls"),
        ("Change Log",          "Tracks fine-tuning events, prompt updates, integration changes"),
    ]
    for art, desc in artifacts:
        print(f"  {GREEN}✓{RESET}  {BOLD}{art:<26}{RESET} {desc}")
        time.sleep(0.1)

    print(f"\n{CYAN}{'═'*70}{RESET}")
    print(f"\n  {BOLD}EXAM KEY CONCEPTS:{RESET}\n")
    concepts = [
        ("Risk statement",   "Condition → Consequence → Affected Asset"),
        ("Risk appetite",    "Organization's willingness to accept risk; drives automation thresholds"),
        ("Risk register",    "Living artifact — reviewed after every model or integration change"),
        ("Model card",       "Documents use case, limitations, validation — governance evidence"),
        ("Threat model gap", "Missing surface coverage = undocumented risk = unmanaged exposure"),
    ]
    for term, tip in concepts:
        print(f"  {BOLD}{CYAN}{term:<18}{RESET} {tip}")
    print(f"\n{CYAN}{'═'*70}{RESET}")
    print(f"\n  {BOLD}{CYAN}TRY IT:{RESET}")
    print(f"  Change SYSTEM['human_approval'] = True.")
    print(f"  Observe how the excessive agency threat score changes.\n")
    print(f"{CYAN}{'═'*70}{RESET}\n")

if __name__ == "__main__":
    try: run()
    except KeyboardInterrupt: print("\n  Demo interrupted."); sys.exit(0)
