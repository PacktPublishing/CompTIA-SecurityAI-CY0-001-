#!/usr/bin/env python3
"""
SecAI+ CY0-001 | Episode 40 Demo
Fraud Detection and Pattern Recognition
────────────────────────────────────────
Simulates three fraud detection ML techniques:
1. Supervised classification (feature-based scoring)
2. Anomaly detection (behavioral baseline deviation)
3. Graph analysis (fraud network cluster detection)
Also demonstrates real-time risk scoring and behavioral biometrics.
"""

import time, statistics, hashlib
from dataclasses import dataclass, field
from typing import Optional

RESET  = "\033[0m";  BOLD   = "\033[1m"
TEAL   = "\033[36m"; BLUE   = "\033[34m"
GREEN  = "\033[32m"; YELLOW = "\033[33m"
RED    = "\033[31m"; GREY   = "\033[90m"

def banner(t):
    w = 68
    print(f"\n{BOLD}{TEAL}{'─'*w}\n  {t}\n{'─'*w}{RESET}")

def score_row(label, score, threshold=0.65, detail=""):
    col = RED if score >= threshold else (YELLOW if score >= 0.40 else GREEN)
    verdict = "FRAUD" if score >= threshold else ("REVIEW" if score >= 0.40 else "LEGIT")
    print(f"  {col}[{verdict}]{RESET}  {label:<42}  score={col}{score:.3f}{RESET}  {GREY}{detail}{RESET}")
    time.sleep(0.05)

def section(t):
    print(f"\n{BOLD}{BLUE}▶  {t}{RESET}")

# ── Transaction dataset ────────────────────────────────────────────────────
@dataclass
class Transaction:
    id: str
    account: str
    amount: float
    merchant_country: str
    account_home_country: str
    time_of_day: int        # hour 0-23
    merchant_category: str
    device_known: bool
    velocity_last_hour: int  # transactions in last hour
    typical_amount: float    # account's typical transaction size

TRANSACTIONS = [
    Transaction("T001","ACC-001", 45.00,  "US","US", 14,"GROCERY",      True,  2, 52.00),
    Transaction("T002","ACC-001", 8500.00,"RU","US", 3, "WIRE_TRANSFER", False, 1, 52.00),
    Transaction("T003","ACC-002", 22.00,  "US","US", 12,"RESTAURANT",    True,  1, 35.00),
    Transaction("T004","ACC-003", 980.00, "BR","US", 2, "ELECTRONICS",   False, 8, 120.00),
    Transaction("T005","ACC-002", 15.00,  "US","US", 19,"COFFEE",        True,  2, 35.00),
    Transaction("T006","ACC-004", 1200.00,"CN","UK", 4, "LUXURY",        False, 5, 85.00),
    Transaction("T007","ACC-001", 55.00,  "US","US", 10,"GROCERY",       True,  1, 52.00),
    Transaction("T008","ACC-005", 75000.00,"XX","US",1, "CRYPTO_EXCHANGE",False,12, 200.00),
]

# ── 1. Supervised classification (simplified feature scoring) ─────────────
def supervised_score(t: Transaction) -> float:
    score = 0.0
    if t.merchant_country != t.account_home_country: score += 0.30
    if t.device_known == False:                       score += 0.25
    if t.time_of_day < 5 or t.time_of_day > 23:      score += 0.15
    if t.velocity_last_hour >= 5:                     score += 0.20
    if t.amount > t.typical_amount * 10:              score += 0.30
    if t.merchant_category in ("WIRE_TRANSFER","CRYPTO_EXCHANGE","LUXURY"): score += 0.15
    return min(score, 1.0)

# ── 2. Anomaly detection (behavioral baseline deviation) ──────────────────
ACCOUNT_BASELINES = {
    "ACC-001": {"mean_amount": 52.0,  "std_amount": 15.0,  "typical_countries": {"US"},     "typical_hours": range(8,22)},
    "ACC-002": {"mean_amount": 35.0,  "std_amount": 10.0,  "typical_countries": {"US"},     "typical_hours": range(7,23)},
    "ACC-003": {"mean_amount": 120.0, "std_amount": 40.0,  "typical_countries": {"US","CA"},"typical_hours": range(9,21)},
    "ACC-004": {"mean_amount": 85.0,  "std_amount": 25.0,  "typical_countries": {"UK","FR"},"typical_hours": range(8,22)},
    "ACC-005": {"mean_amount": 200.0, "std_amount": 50.0,  "typical_countries": {"US"},     "typical_hours": range(9,20)},
}

def anomaly_score(t: Transaction) -> float:
    b = ACCOUNT_BASELINES.get(t.account)
    if not b: return 0.5
    score = 0.0
    z = abs(t.amount - b["mean_amount"]) / max(b["std_amount"], 1)
    score += min(z * 0.12, 0.50)
    if t.merchant_country not in b["typical_countries"]: score += 0.25
    if t.time_of_day not in b["typical_hours"]:          score += 0.15
    return min(score, 1.0)

# ── 3. Graph analysis (fraud ring detection) ──────────────────────────────
TRANSACTION_GRAPH = {
    # account → set of (merchant_ip, device_fingerprint) shared with known fraud
    "ACC-003": {"shared_device_fraud_ring": True,  "connected_fraud_accounts": 3},
    "ACC-004": {"shared_device_fraud_ring": True,  "connected_fraud_accounts": 7},
    "ACC-005": {"shared_device_fraud_ring": False, "connected_fraud_accounts": 0},
    "ACC-001": {"shared_device_fraud_ring": False, "connected_fraud_accounts": 0},
    "ACC-002": {"shared_device_fraud_ring": False, "connected_fraud_accounts": 0},
}

def graph_score(t: Transaction) -> float:
    g = TRANSACTION_GRAPH.get(t.account, {})
    score = 0.0
    if g.get("shared_device_fraud_ring"): score += 0.45
    connections = g.get("connected_fraud_accounts", 0)
    score += min(connections * 0.06, 0.30)
    return min(score, 1.0)

# ── Ensemble final score ───────────────────────────────────────────────────
def ensemble(t: Transaction) -> dict:
    sup = supervised_score(t)
    anom = anomaly_score(t)
    graph = graph_score(t)
    final = sup * 0.45 + anom * 0.35 + graph * 0.20
    return {"supervised": round(sup,3), "anomaly": round(anom,3),
            "graph": round(graph,3), "final": round(final,3)}

# ── Run analysis ──────────────────────────────────────────────────────────
banner("SecAI+  |  Episode 40  |  Fraud Detection ML Simulator")

section("Supervised Classification Scoring")
for t in TRANSACTIONS:
    score_row(f"{t.id} ${t.amount:>10,.2f} [{t.merchant_category[:12]}]",
              supervised_score(t), detail=f"country={t.merchant_country} device_known={t.device_known}")

section("Anomaly Detection (Behavioral Baseline Deviation)")
for t in TRANSACTIONS:
    b = ACCOUNT_BASELINES.get(t.account, {})
    z = abs(t.amount - b.get("mean_amount",0)) / max(b.get("std_amount",1), 1)
    score_row(f"{t.id} {t.account} ${t.amount:>10,.2f}",
              anomaly_score(t), detail=f"amount_z={z:.1f} country_match={t.merchant_country in b.get('typical_countries',set())}")

section("Graph Analysis (Fraud Ring Detection)")
for t in TRANSACTIONS:
    g = TRANSACTION_GRAPH.get(t.account, {})
    score_row(f"{t.id} {t.account}",
              graph_score(t), detail=f"ring={g.get('shared_device_fraud_ring',False)} connected_fraud={g.get('connected_fraud_accounts',0)}")

section("Ensemble Risk Scores (Final Real-Time Decision)")
fraud_count = 0
for t in TRANSACTIONS:
    scores = ensemble(t)
    f = scores["final"]
    col = RED if f >= 0.65 else (YELLOW if f >= 0.40 else GREEN)
    verdict = f"{RED}DECLINE{RESET}" if f >= 0.65 else (f"{YELLOW}REVIEW{RESET}" if f >= 0.40 else f"{GREEN}APPROVE{RESET}")
    if f >= 0.65: fraud_count += 1
    print(f"  {col}{'▶':2}{RESET}  {t.id}  ${t.amount:>10,.2f}  "
          f"sup={scores['supervised']:.2f} anom={scores['anomaly']:.2f} graph={scores['graph']:.2f}  "
          f"FINAL={col}{f:.3f}{RESET}  → {verdict}")
    time.sleep(0.05)

section("Behavioral Biometrics — Continuous Authentication")
SESSIONS = [
    {"user": "alice", "typing_wpm": 68, "mouse_avg_speed": 420, "scroll_pattern": "smooth",    "legitimate": True},
    {"user": "alice", "typing_wpm": 112,"mouse_avg_speed": 850, "scroll_pattern": "erratic",   "legitimate": False},
    {"user": "bob",   "typing_wpm": 55, "mouse_avg_speed": 310, "scroll_pattern": "smooth",    "legitimate": True},
    {"user": "bob",   "typing_wpm": 98, "mouse_avg_speed": 780, "scroll_pattern": "mechanical","legitimate": False},
]
BASELINES = {
    "alice": {"typing_wpm": 70, "mouse_avg_speed": 430},
    "bob":   {"typing_wpm": 58, "mouse_avg_speed": 320},
}

for s in SESSIONS:
    bl = BASELINES[s["user"]]
    typing_dev = abs(s["typing_wpm"] - bl["typing_wpm"]) / bl["typing_wpm"]
    mouse_dev  = abs(s["mouse_avg_speed"] - bl["mouse_avg_speed"]) / bl["mouse_avg_speed"]
    combined   = (typing_dev + mouse_dev) / 2
    flagged    = combined > 0.30
    col        = RED if flagged else GREEN
    print(f"  {col}{'[FLAGGED]' if flagged else '[NORMAL ]'}{RESET}  "
          f"{s['user']} — typing_dev={typing_dev:.0%} mouse_dev={mouse_dev:.0%}  "
          f"scroll={s['scroll_pattern']:<12}  "
          f"{GREY}{'stolen credential suspected' if flagged else 'consistent with baseline'}{RESET}")
    time.sleep(0.04)

banner("Summary")
print(f"  Transactions analyzed: {len(TRANSACTIONS)}")
print(f"  {RED}Declined (fraud score ≥ 0.65){RESET}: {fraud_count}")
print(f"  Behavioral sessions flagged: 2 (stolen credential patterns detected)")

print(f"\n{BOLD}{TEAL}Exam Key Concepts — Episode 40{RESET}")
for c, n in [
    ("Three ML techniques",    "Supervised (labeled), anomaly (baseline), graph (entity relationships)"),
    ("Behavioral biometrics",  "Continuous authentication — detects stolen credentials by behavioral deviation"),
    ("Real-time scoring",      "Sub-second latency at scale — every transaction scored before authorization"),
    ("Explainability required","Declined decisions must be justifiable — regulatory AND operational requirement"),
    ("Adversarial adaptation", "Fraud patterns evolve — continuous retraining + performance monitoring required"),
]:
    print(f"  {TEAL}•{RESET}  {BOLD}{c:<26}{RESET}  {GREY}{n}{RESET}")

print(f"""
{BOLD}{'─'*68}
Try It — Student Exercise
{'─'*68}{RESET}
1. Add a new transaction with amount=$49.00 to a US account from
   a US merchant at 2pm — does it score as LEGIT across all models?

2. Modify T002 to use a known device (device_known=True) and see how
   the supervised score changes — is it still flagged?

3. Connect ACC-005 to the fraud ring (shared_device_fraud_ring=True)
   and observe how the graph score changes T008's ensemble decision.

4. Add a new BASELINES entry for "carol" and create a session where
   typing speed doubles — does behavioral biometrics flag it?
{GREY}SecAI+ | CY0-001 | Episode 40{RESET}
""")
