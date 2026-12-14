"""
owasp_llm_top10_scanner.py
SecAI+ Episode 13 — Applying OWASP LLM Top 10

CONCEPT: Evaluates a configured AI deployment against all 10 OWASP LLM
vulnerability categories, produces a risk-rated findings report.

REQUIREMENTS: Python 3.10+ | No external libraries
RUN: python owasp_llm_top10_scanner.py
"""
import time, sys

GREEN="\033[92m"; CYAN="\033[96m"; YELLOW="\033[93m"; RED="\033[91m"
BOLD="\033[1m"; RESET="\033[0m"; MAGENTA="\033[95m"

# ── Deployment config — change these to see different results ─────────────
DEPLOYMENT = {
    "public_api":           True,
    "authentication":       True,
    "rag_enabled":          True,
    "agent_mode":           False,   # Try: AGENT_MODE = True
    "tool_execution":       False,
    "output_filtering":     True,
    "rate_limiting":        True,
    "human_review_thresh":  0.70,    # confidence below this → human review
    "training_data_public": True,
    "fine_tuned_internal":  True,
    "plugin_validation":    False,
}

# ── OWASP LLM Top 10 catalog ──────────────────────────────────────────────
OWASP = [
    {
        "id":    "LLM01",
        "name":  "Prompt Injection",
        "layer": "Inference Interface",
        "desc":  "Attacker manipulates model via crafted input or retrieved content",
        "check": lambda d: "HIGH"   if d["public_api"] and not d["output_filtering"] else
                           "MEDIUM" if d["public_api"] else "LOW",
        "mitig": "Template enforcement, input validation, context labeling",
    },
    {
        "id":    "LLM02",
        "name":  "Insecure Output Handling",
        "layer": "Output Layer",
        "desc":  "Model output passed to downstream systems without sanitization",
        "check": lambda d: "HIGH"   if not d["output_filtering"] else "LOW",
        "mitig": "Output sanitization, schema validation before downstream use",
    },
    {
        "id":    "LLM03",
        "name":  "Training Data Poisoning",
        "layer": "Data Layer",
        "desc":  "Malicious data corrupts model behavior during training",
        "check": lambda d: "HIGH"   if d["training_data_public"] else "MEDIUM",
        "mitig": "Dataset provenance, integrity hashing, anomaly detection",
    },
    {
        "id":    "LLM04",
        "name":  "Model Denial of Service",
        "layer": "Infrastructure",
        "desc":  "Crafted inputs exhaust computational resources",
        "check": lambda d: "HIGH"   if not d["rate_limiting"] else "LOW",
        "mitig": "Rate limiting, token budgets, resource monitoring",
    },
    {
        "id":    "LLM05",
        "name":  "Supply Chain Vulnerabilities",
        "layer": "Supply Chain",
        "desc":  "Pre-trained models, datasets or plugins compromised upstream",
        "check": lambda d: "HIGH"   if d["training_data_public"] and not d["plugin_validation"] else "MEDIUM",
        "mitig": "Integrity verification of all external components, AI SBOM",
    },
    {
        "id":    "LLM06",
        "name":  "Sensitive Information Disclosure",
        "layer": "Model + Interface",
        "desc":  "Model reveals confidential training data, context, or system prompts",
        "check": lambda d: "HIGH"   if d["fine_tuned_internal"] and not d["output_filtering"] else
                           "MEDIUM" if d["fine_tuned_internal"] else "LOW",
        "mitig": "Data minimization, output filtering, least-privilege context",
    },
    {
        "id":    "LLM07",
        "name":  "Insecure Plugin Design",
        "layer": "Integration Layer",
        "desc":  "Plugin integrations lack authentication, validation, or scope limits",
        "check": lambda d: "HIGH"   if (d["agent_mode"] or d["tool_execution"]) and not d["plugin_validation"] else
                           "MEDIUM" if d["agent_mode"] or d["tool_execution"] else "LOW",
        "mitig": "Strict plugin permissions, input validation at every integration point",
    },
    {
        "id":    "LLM08",
        "name":  "Excessive Agency",
        "layer": "Integration Layer",
        "desc":  "Model granted permissions beyond function and acts autonomously",
        "check": lambda d: "CRITICAL" if d["tool_execution"] and not d["human_review_thresh"] else
                           "HIGH"     if d["agent_mode"] else "LOW",
        "mitig": "Least privilege, human approval checkpoints, action scope restriction",
    },
    {
        "id":    "LLM09",
        "name":  "Overreliance",
        "layer": "Operational",
        "desc":  "Users treat model outputs as authoritative without verification",
        "check": lambda d: "HIGH"   if d["human_review_thresh"] < 0.80 else "MEDIUM",
        "mitig": "Confidence disclosure, human review thresholds, output disclaimers",
    },
    {
        "id":    "LLM10",
        "name":  "Model Theft",
        "layer": "Model Layer",
        "desc":  "Attacker replicates model via systematic API probing",
        "check": lambda d: "HIGH"   if d["public_api"] and not d["rate_limiting"] else
                           "MEDIUM" if d["public_api"] else "LOW",
        "mitig": "Rate limiting, output restriction, query pattern anomaly detection",
    },
]

RISK_COLOR = {"CRITICAL": RED, "HIGH": RED, "MEDIUM": YELLOW, "LOW": GREEN}
RISK_ORDER  = {"CRITICAL": 4, "HIGH": 3, "MEDIUM": 2, "LOW": 1}

def run():
    print(f"\n{CYAN}{'═'*70}{RESET}")
    print(f"{BOLD}{CYAN}  SecAI+ Ep13 — OWASP LLM Top 10 Scanner{RESET}")
    print(f"  Evaluating deployment against all 10 vulnerability categories")
    print(f"{CYAN}{'═'*70}{RESET}\n")

    print(f"  {BOLD}Deployment profile:{RESET}")
    flags = [k for k,v in DEPLOYMENT.items() if v is True]
    risks  = [k for k,v in DEPLOYMENT.items() if v is False]
    for f in flags:  print(f"    {GREEN}✓{RESET}  {f}")
    for r in risks:  print(f"    {YELLOW}⚠{RESET}  {r} (disabled/missing)")
    print()

    print(f"  {BOLD}{CYAN}Running assessment...{RESET}\n")
    time.sleep(0.5)

    findings = []
    for item in OWASP:
        rating = item["check"](DEPLOYMENT)
        findings.append((rating, item))
        rc = RISK_COLOR.get(rating, RESET)
        time.sleep(0.15)
        print(f"  {CYAN}{item['id']}{RESET} {item['name']:<36} {rc}{BOLD}{rating:<8}{RESET}  [{item['layer']}]")

    # Summary report
    print(f"\n{CYAN}{'─'*70}{RESET}")
    print(f"\n  {BOLD}FINDINGS REPORT — sorted by severity{RESET}\n")
    sorted_findings = sorted(findings, key=lambda x: RISK_ORDER[x[0]], reverse=True)
    for rating, item in sorted_findings:
        if rating in ("CRITICAL","HIGH","MEDIUM"):
            rc = RISK_COLOR[rating]
            print(f"  {rc}{BOLD}[{rating}]{RESET}  {BOLD}{item['id']} — {item['name']}{RESET}")
            print(f"          {item['desc']}")
            print(f"          {GREEN}→ {item['mitig']}{RESET}\n")
            time.sleep(0.1)

    # Stats
    counts = {r: sum(1 for rat,_ in findings if rat==r) for r in ("CRITICAL","HIGH","MEDIUM","LOW")}
    print(f"{CYAN}{'─'*70}{RESET}")
    print(f"\n  {BOLD}Summary:{RESET}  ", end="")
    for r,c in counts.items():
        if c: print(f"{RISK_COLOR[r]}{r}: {c}{RESET}  ", end="")
    print(f"\n\n  {BOLD}Overall posture:{RESET} ", end="")
    if counts["CRITICAL"] > 0 or counts["HIGH"] > 3:
        print(f"{RED}POOR — immediate remediation required{RESET}")
    elif counts["HIGH"] > 0:
        print(f"{YELLOW}MODERATE — address HIGH findings before production{RESET}")
    else:
        print(f"{GREEN}ACCEPTABLE — review MEDIUM findings{RESET}")

    # Exam concepts
    print(f"\n{CYAN}{'═'*70}{RESET}")
    print(f"\n  {BOLD}EXAM KEY CONCEPTS:{RESET}\n")
    concepts = [
        ("LLM01", "Prompt Injection — most tested; direct and indirect variants"),
        ("LLM03", "Training Data Poisoning — data layer; preventive-stage attack"),
        ("LLM06", "Sensitive Info Disclosure — system prompt extraction scenario"),
        ("LLM08", "Excessive Agency — governance + architecture failure, not model bug"),
        ("LLM09", "Overreliance — human risk, not technical; confidence thresholds"),
    ]
    for id_, tip in concepts:
        print(f"  {BOLD}{CYAN}{id_:<8}{RESET} {tip}")
    print(f"\n{CYAN}{'═'*70}{RESET}")
    print(f"\n  {BOLD}{CYAN}TRY IT:{RESET}")
    print(f"  Set DEPLOYMENT['agent_mode'] = True and 'plugin_validation' = False.")
    print(f"  Observe how LLM07 and LLM08 scores change.\n")
    print(f"{CYAN}{'═'*70}{RESET}\n")

if __name__ == "__main__":
    try: run()
    except KeyboardInterrupt: print("\n  Demo interrupted."); sys.exit(0)
