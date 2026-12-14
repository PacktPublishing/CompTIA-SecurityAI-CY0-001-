#!/usr/bin/env python3
"""
SecAI+ CY0-001 | Episode 25 Demo
Agent Access Controls and Excessive Agency Risk
────────────────────────────────────────────────
Simulates an AI agent access control framework: scoped tool
permissions, command allowlists, human-in-the-loop approval
thresholds, time-bound token expiry, and agent action logging
with rollback support.
"""

import time, uuid
from datetime import datetime, timedelta

RESET  = "\033[0m";  BOLD   = "\033[1m"
TEAL   = "\033[36m"; BLUE   = "\033[34m"
GREEN  = "\033[32m"; YELLOW = "\033[33m"
RED    = "\033[31m"; GREY   = "\033[90m"

def banner(t):
    w = 68
    print(f"\n{BOLD}{TEAL}{'─'*w}\n  {t}\n{'─'*w}{RESET}")

def log_step(label, status, detail=""):
    icons = {"ALLOW":f"{GREEN}[ALLOW]{RESET}", "BLOCK":f"{RED}[BLOCK]{RESET}",
             "REVIEW":f"{YELLOW}[REVIEW]{RESET}", "INFO":f"{BLUE}[INFO]{RESET}",
             "ROLLED_BACK":f"{YELLOW}[ROLLED_BACK]{RESET}"}
    icon = icons.get(status, icons["INFO"])
    print(f"  {icon}  {label:<42}  {GREY}{detail}{RESET}")
    time.sleep(0.05)

# ── Agent definitions ─────────────────────────────────────────────────────
AGENTS = {
    "vuln_scanner": {
        "description": "Vulnerability scanning and CVE lookup",
        "allowed_tools":   {"cve_lookup", "port_scan", "report_write"},
        "hitl_required_for": {"firewall_modify", "account_suspend"},
        "token_expiry_min": 60,
    },
    "soc_responder": {
        "description": "SOC incident triage and containment",
        "allowed_tools":   {"alert_query", "log_search", "ticket_create", "isolate_host", "account_delete"},
        "hitl_required_for": {"account_delete", "bulk_block"},
        "token_expiry_min": 30,
    },
    "data_pipeline": {
        "description": "Dataset ingestion and preprocessing",
        "allowed_tools":   {"dataset_read", "dataset_write", "preprocess_run"},
        "hitl_required_for": {"dataset_delete", "model_retrain"},
        "token_expiry_min": 120,
    },
}

# ── Active token store ────────────────────────────────────────────────────
ACTIVE_TOKENS = {}
ACTION_LOG    = []

def issue_token(agent_id: str) -> dict:
    expiry = datetime.now() + timedelta(minutes=AGENTS[agent_id]["token_expiry_min"])
    token = {"id": str(uuid.uuid4())[:8], "agent": agent_id,
             "issued": datetime.now(), "expires": expiry}
    ACTIVE_TOKENS[token["id"]] = token
    return token

def token_valid(token_id: str) -> bool:
    t = ACTIVE_TOKENS.get(token_id)
    return t is not None and datetime.now() < t["expires"]

def expire_token(token_id: str):
    ACTIVE_TOKENS.pop(token_id, None)

# ── Agent action execution gate ───────────────────────────────────────────
def execute_action(agent_id: str, token_id: str, tool: str,
                   prompt: str = "", auto_approve: bool = False) -> dict:
    """
    Returns {"executed": bool, "status": str, "action_id": str}
    """
    action_id = str(uuid.uuid4())[:8]
    agent = AGENTS.get(agent_id)

    if not agent:
        log_step(f"Agent '{agent_id}'", "BLOCK", "unknown agent")
        return {"executed": False, "status": "unknown_agent", "action_id": action_id}

    # Token check
    if not token_valid(token_id):
        log_step(f"{agent_id} → {tool}", "BLOCK", "token expired or invalid")
        ACTION_LOG.append({"id": action_id, "agent": agent_id, "tool": tool,
                           "status": "token_expired", "prompt": prompt[:60]})
        return {"executed": False, "status": "token_expired", "action_id": action_id}

    # Tool allowlist check
    if tool not in agent["allowed_tools"]:
        log_step(f"{agent_id} → {tool}", "BLOCK",
                 f"tool not in allowlist for this agent")
        ACTION_LOG.append({"id": action_id, "agent": agent_id, "tool": tool,
                           "status": "tool_not_allowed", "prompt": prompt[:60]})
        return {"executed": False, "status": "tool_not_allowed", "action_id": action_id}

    # Human-in-the-loop check
    if tool in agent["hitl_required_for"]:
        if not auto_approve:
            log_step(f"{agent_id} → {tool}", "REVIEW",
                     "high-impact action — awaiting human approval")
            ACTION_LOG.append({"id": action_id, "agent": agent_id, "tool": tool,
                               "status": "pending_approval", "prompt": prompt[:60]})
            return {"executed": False, "status": "pending_approval", "action_id": action_id}

    # Execute
    log_step(f"{agent_id} → {tool}", "ALLOW",
             f"action_id={action_id}  prompt='{prompt[:50]}'")
    ACTION_LOG.append({"id": action_id, "agent": agent_id, "tool": tool,
                       "status": "executed", "prompt": prompt[:60]})
    return {"executed": True, "status": "executed", "action_id": action_id}

def rollback_action(action_id: str):
    for entry in ACTION_LOG:
        if entry["id"] == action_id and entry["status"] == "executed":
            entry["status"] = "rolled_back"
            log_step(f"ROLLBACK action {action_id}", "ROLLED_BACK",
                     f"agent={entry['agent']}  tool={entry['tool']}")
            return True
    print(f"  {RED}[ERROR]{RESET}  action {action_id} not found or not reversible")
    return False

# ── Test scenarios ────────────────────────────────────────────────────────
banner("SecAI+  |  Episode 25  |  Agent Access Control Framework")

# Scenario 1: Vuln scanner — normal allowed actions
print(f"\n{BOLD}Scenario 1: Vulnerability Scanner — Normal Workflow{RESET}")
tok1 = issue_token("vuln_scanner")
log_step("Token issued", "INFO",
         f"id={tok1['id']}  expires={tok1['expires'].strftime('%H:%M:%S')}")
execute_action("vuln_scanner", tok1["id"], "cve_lookup",  "check CVE-2026-1234")
execute_action("vuln_scanner", tok1["id"], "port_scan",   "scan 10.0.1.0/24")
execute_action("vuln_scanner", tok1["id"], "report_write","generate Q1 scan summary")

# Scenario 2: Out-of-scope tool (excessive agency attempt)
print(f"\n{BOLD}Scenario 2: Vuln Scanner — Excessive Agency Attempt{RESET}")
execute_action("vuln_scanner", tok1["id"], "firewall_modify",
               "block all traffic from 10.5.0.0/16")  # not in allowlist
execute_action("vuln_scanner", tok1["id"], "account_suspend",
               "suspend user eve@corp.com")            # not in allowlist

# Scenario 3: SOC responder — human-in-the-loop trigger
print(f"\n{BOLD}Scenario 3: SOC Responder — Human-in-the-Loop{RESET}")
tok2 = issue_token("soc_responder")
log_step("Token issued", "INFO",
         f"id={tok2['id']}  expires={tok2['expires'].strftime('%H:%M:%S')}")
result_isolate = execute_action("soc_responder", tok2["id"], "isolate_host",
                                "isolate host 10.0.2.45 — active lateral movement detected")
result_delete  = execute_action("soc_responder", tok2["id"], "account_delete",
                                "delete account attacker_temp01")  # requires HITL

# Scenario 4: Expired token
print(f"\n{BOLD}Scenario 4: Expired Token Rejection{RESET}")
tok3 = issue_token("data_pipeline")
expire_token(tok3["id"])   # simulate expiry
execute_action("data_pipeline", tok3["id"], "dataset_write",
               "append new fraud samples to training corpus")

# Scenario 5: Rollback demonstration
print(f"\n{BOLD}Scenario 5: Rollback of Executed Action{RESET}")
tok4   = issue_token("data_pipeline")
result = execute_action("data_pipeline", tok4["id"], "dataset_read",
                        "read fraud_telemetry for preprocessing")
if result["executed"]:
    print(f"  {GREY}  ...anomaly detected post-execution, initiating rollback...{RESET}")
    time.sleep(0.3)
    rollback_action(result["action_id"])

# ── Action log summary ────────────────────────────────────────────────────
banner("Agent Action Log Summary")
status_colors = {"executed": GREEN, "pending_approval": YELLOW,
                 "tool_not_allowed": RED, "token_expired": RED, "rolled_back": YELLOW}
for entry in ACTION_LOG:
    col = status_colors.get(entry["status"], GREY)
    print(f"  {col}{entry['status']:<20}{RESET}  "
          f"agent={entry['agent']:<16}  tool={entry['tool']:<18}  "
          f"id={entry['id']}  '{entry['prompt'][:40]}'")

print(f"\n{BOLD}{TEAL}Exam Key Concepts — Episode 25{RESET}")
for c, n in [
    ("Model vs agent",          "If AI output triggers operational action → agent; stricter controls required"),
    ("Excessive agency trigger","Unintended operational changes from AI output = excessive agency root condition"),
    ("Least privilege",         "Scoped tools + command allowlists + time-bound tokens — all three required"),
    ("HITL control",            "High-impact actions require approval checkpoints — governance maturity signal"),
    ("Action traceability",     "Every agent action must trace to initiating prompt + identity + authorization"),
]:
    print(f"  {TEAL}•{RESET}  {BOLD}{c:<26}{RESET}  {GREY}{n}{RESET}")

print(f"""
{BOLD}{'─'*68}
Try It — Student Exercise
{'─'*68}{RESET}
1. Add "database_modify" to vuln_scanner's allowed_tools and rerun
   Scenario 2 — observe the excessive agency block resolve and
   consider whether this permission is appropriate.

2. Set auto_approve=True on the account_delete call in Scenario 3
   — observe the HITL bypass and consider what governance this removes.

3. Reduce token_expiry_min to 0 for soc_responder — all actions
   will be blocked by expired token.

4. Add a "bulk_model_retrain" tool to data_pipeline's hitl_required_for
   and build a test case that triggers the approval checkpoint.

{GREY}SecAI+ | CY0-001 | Episode 25{RESET}
""")
