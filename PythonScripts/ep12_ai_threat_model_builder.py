"""
ai_threat_model_builder.py
SecAI+ Episode 12 — AI Threat Modeling Foundations

CONCEPT: Applies the 6-step AI threat modeling process to a simulated
enterprise security chatbot with RAG and tool integration.
Produces a prioritized risk register across all 4 attack surfaces.

REQUIREMENTS: Python 3.10+ | No external libraries
RUN: python ai_threat_model_builder.py
"""
import time, sys

GREEN="\033[92m"; CYAN="\033[96m"; YELLOW="\033[93m"; RED="\033[91m"
BOLD="\033[1m"; RESET="\033[0m"; MAGENTA="\033[95m"; BLUE="\033[94m"
SEP="─"*70

def sep(char="─", color=CYAN): print(color+char*70+RESET)
def hdr(text, color=CYAN): sep("═",color); print(f"{color}{BOLD}  {text}{RESET}"); sep("═",color)
def pause(t=0.3): time.sleep(t)

# ── System configuration ──────────────────────────────────────────────────
SYSTEM_CONFIG = {
    "name": "SecOps AI Assistant",
    "function": "Security operations triage, threat summarization, alert analysis",
    "inference_api": "internal",          # "internal" or "public"
    "authentication": True,
    "rag_enabled": True,
    "rag_source": "internal_threat_intel_db",
    "tool_integration": True,
    "tools": ["ticketing_system", "siem_query"],
    "training_data_external": True,
    "fine_tuned": True,
    "fine_tune_data": "internal_incident_reports",
    "processes_pii": False,
    "human_approval_required": False,     # Try setting to True
}

# ── Threat catalog (surface, name, owasp, atlas, base_likelihood, base_impact) ──
THREATS = [
    # DATA LAYER
    ("Data Layer",    "Training data poisoning via external source", "LLM03", "ML Supply Chain Compromise",    "HIGH",   "HIGH"),
    ("Data Layer",    "Fine-tune data leakage (internal incidents)", "LLM06", "Model Inversion Attack",         "MEDIUM", "HIGH"),
    ("Data Layer",    "RAG knowledge base poisoning",                "LLM01", "Prompt Injection via RAG",       "HIGH",   "HIGH"),
    # MODEL LAYER
    ("Model Layer",   "Model extraction via API probing",            "LLM10", "ML Model Extraction",            "LOW",    "HIGH"),
    ("Model Layer",   "Membership inference on training data",       "LLM06", "Membership Inference Attack",    "MEDIUM", "MEDIUM"),
    # INFERENCE INTERFACE
    ("Interface",     "Direct prompt injection",                     "LLM01", "Prompt Injection",               "HIGH",   "HIGH"),
    ("Interface",     "System prompt extraction",                    "LLM06", "Exfiltration via Prompt Inject.", "MEDIUM", "MEDIUM"),
    ("Interface",     "Jailbreaking guardrails",                     "LLM01", "Jailbreak / Policy Bypass",      "HIGH",   "MEDIUM"),
    ("Interface",     "Overreliance on AI triage output",            "LLM09", "Automation Bias",                "HIGH",   "HIGH"),
    # INTEGRATION LAYER
    ("Integration",   "Excessive agency via ticketing tool",         "LLM08", "Privilege Escalation via Tool",  "HIGH",   "HIGH"),
    ("Integration",   "Indirect injection via SIEM results",         "LLM01", "Prompt Injection (Indirect)",    "HIGH",   "HIGH"),
    ("Integration",   "Insecure plugin: SIEM query expansion",       "LLM07", "Insecure Plugin Design",         "MEDIUM", "HIGH"),
]

RISK_SCORE = {"HIGH": 3, "MEDIUM": 2, "LOW": 1}
RISK_COLOR = {"HIGH": RED, "MEDIUM": YELLOW, "LOW": GREEN}

def score(likelihood, impact):
    return RISK_SCORE[likelihood] * RISK_SCORE[impact]

def risk_tier(s):
    if s >= 6: return "CRITICAL", RED
    if s >= 4: return "HIGH",     YELLOW
    if s >= 2: return "MEDIUM",   CYAN
    return "LOW", GREEN

def adjust_for_config(threats, cfg):
    """Adjust likelihood based on system configuration."""
    adjusted = []
    for surface, name, owasp, atlas, likelihood, impact in threats:
        l = likelihood
        # Public API increases extraction and injection risk
        if cfg["inference_api"] == "public":
            if "extraction" in name.lower() or "injection" in name.lower():
                l = "HIGH"
        # No auth increases all risks
        if not cfg["authentication"]:
            l = "HIGH"
        # No human approval increases agency risk
        if not cfg["human_approval_required"] and "agency" in name.lower():
            l = "HIGH"
        adjusted.append((surface, name, owasp, atlas, l, impact))
    return adjusted

def run():
    hdr("SecAI+ Ep12 — AI Threat Model Builder", CYAN)
    print(f"\n  {BOLD}System:{RESET} {SYSTEM_CONFIG['name']}")
    print(f"  {BOLD}Function:{RESET} {SYSTEM_CONFIG['function']}\n")
    pause(0.4)

    # ── Step 1: Scope ─────────────────────────────────────────────────────
    sep()
    print(f"\n  {BOLD}{CYAN}STEP 1: SYSTEM SCOPE DEFINITION{RESET}\n")
    scope_items = [
        ("Function",         SYSTEM_CONFIG["function"]),
        ("Inference API",    SYSTEM_CONFIG["inference_api"].upper()),
        ("Authentication",   "YES" if SYSTEM_CONFIG["authentication"] else "⚠  NO"),
        ("RAG enabled",      f"YES — source: {SYSTEM_CONFIG['rag_source']}" if SYSTEM_CONFIG["rag_enabled"] else "NO"),
        ("Tool integration", f"YES — {', '.join(SYSTEM_CONFIG['tools'])}" if SYSTEM_CONFIG["tool_integration"] else "NO"),
        ("External training data", "YES" if SYSTEM_CONFIG["training_data_external"] else "NO"),
        ("Fine-tuned on",    SYSTEM_CONFIG["fine_tune_data"] if SYSTEM_CONFIG["fine_tuned"] else "NO"),
        ("Human approval",   "YES" if SYSTEM_CONFIG["human_approval_required"] else f"{YELLOW}⚠  NO{RESET}"),
    ]
    for k, v in scope_items:
        color = RED if "⚠" in str(v) else RESET
        print(f"  {BOLD}{k:<22}{RESET} {color}{v}{RESET}")
        pause(0.15)

    # ── Step 2-3: Threat identification ──────────────────────────────────
    print(f"\n  {BOLD}{CYAN}STEPS 2–3: SYSTEM DECOMPOSITION & THREAT IDENTIFICATION{RESET}\n")
    threats = adjust_for_config(THREATS, SYSTEM_CONFIG)
    surfaces = ["Data Layer","Model Layer","Interface","Integration"]
    for surface in surfaces:
        surface_threats = [(n,o,a,l,i) for s,n,o,a,l,i in threats if s==surface]
        color = {"Data Layer":BLUE,"Model Layer":MAGENTA,"Interface":YELLOW,"Integration":RED}[surface]
        print(f"  {color}{BOLD}▶ {surface}{RESET}  ({len(surface_threats)} threats identified)")
        for name,owasp,atlas,likelihood,impact in surface_threats:
            s = score(likelihood, impact)
            tier, tc = risk_tier(s)
            print(f"    {tc}[{tier:<8}]{RESET}  {name}")
            print(f"             OWASP: {CYAN}{owasp}{RESET}  |  ATLAS: {owasp}")
            pause(0.1)
        print()

    # ── Step 4: Risk register ─────────────────────────────────────────────
    sep()
    print(f"\n  {BOLD}{CYAN}STEP 4: PRIORITIZED RISK REGISTER{RESET}\n")
    scored = sorted(
        [(score(l,i), surf, name, owasp, atlas, l, i) for surf,name,owasp,atlas,l,i in threats],
        reverse=True
    )
    print(f"  {'#':<3} {'Score':<7} {'Tier':<10} {'Surface':<14} {'Threat'}")
    sep("─")
    for rank, (s, surf, name, owasp, atlas, l, imp) in enumerate(scored, 1):
        tier, tc = risk_tier(s)
        print(f"  {rank:<3} {tc}{s:<7}{RESET} {tc}{tier:<10}{RESET} {surf:<14} {name}")
        pause(0.08)

    # ── Step 5: Control recommendations ──────────────────────────────────
    sep()
    print(f"\n  {BOLD}{CYAN}STEP 5: TOP-5 CONTROL RECOMMENDATIONS{RESET}\n")
    controls = [
        ("RAG knowledge base poisoning",       "Content validation + access control on RAG source; label retrieved content as untrusted"),
        ("Direct prompt injection",            "Template enforcement + injection detection at input layer"),
        ("Excessive agency via ticketing tool","Least privilege tool permissions + human approval before ticket creation/modification"),
        ("Training data poisoning",            "Dataset provenance verification + integrity hashing before fine-tuning"),
        ("Overreliance on AI triage output",   "Confidence score disclosure + mandatory human review for P1/P2 incidents"),
    ]
    for i, (threat, control) in enumerate(controls, 1):
        print(f"  {BOLD}{i}. {RED}{threat}{RESET}")
        print(f"     {GREEN}→ {control}{RESET}\n")
        pause(0.2)

    # ── Exam concepts ─────────────────────────────────────────────────────
    sep("═", CYAN)
    print(f"\n  {BOLD}EXAM KEY CONCEPTS:{RESET}\n")
    concepts = [
        ("4 Attack Surfaces", "Data → Model → Inference Interface → Integration Layer"),
        ("6-Step Process",    "Scope → Decompose → Identify → Score → Control → Document"),
        ("Risk Statement",    "Condition + Consequence + Affected Asset"),
        ("OWASP + ATLAS",     "Complementary catalogs — use both for completeness"),
        ("Trust boundaries",  "Training-inference / System prompt / Tool invocation"),
    ]
    for term, definition in concepts:
        print(f"  {BOLD}{CYAN}{term:<20}{RESET} {definition}")
    print()
    sep("═", CYAN)
    print(f"\n  {BOLD}{CYAN}TRY IT:{RESET}")
    print(f"  Set SYSTEM_CONFIG['inference_api'] = 'public' and")
    print(f"  SYSTEM_CONFIG['authentication'] = False,")
    print(f"  then re-run. Observe how the risk register changes.\n")
    sep("═", CYAN)

if __name__ == "__main__":
    try: run()
    except KeyboardInterrupt: print("\n\n  Demo interrupted."); sys.exit(0)
