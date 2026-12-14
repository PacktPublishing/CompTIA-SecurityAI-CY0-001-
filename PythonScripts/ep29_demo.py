#!/usr/bin/env python3
"""
SecAI+ CY0-001 | Episode 29 Demo
Data Integrity and Output Protection in AI Systems
────────────────────────────────────────────────────
Simulates cryptographic hashing for dataset integrity verification,
append-only log integrity checks, output digital signature verification,
watermark embedding/detection, provenance tracking, and rollback.
"""

import hashlib, time, copy, json
from datetime import datetime

RESET  = "\033[0m";  BOLD   = "\033[1m"
TEAL   = "\033[36m"; BLUE   = "\033[34m"
GREEN  = "\033[32m"; YELLOW = "\033[33m"
RED    = "\033[31m"; GREY   = "\033[90m"

def banner(t):
    print(f"\n{BOLD}{TEAL}{'─'*68}\n  {t}\n{'─'*68}{RESET}")

def step(label, status, detail=""):
    icons = {"PASS":f"{GREEN}[PASS]{RESET}", "WARN":f"{YELLOW}[WARN]{RESET}",
             "FAIL":f"{RED}[FAIL]{RESET}", "INFO":f"{BLUE}[INFO]{RESET}",
             "RESTORED":f"{GREEN}[RESTORED]{RESET}"}
    icon = icons.get(status, icons["INFO"])
    print(f"  {icon}  {label:<40}  {GREY}{detail}{RESET}")
    time.sleep(0.05)

def section(t):
    print(f"\n{BOLD}{BLUE}▶  {t}{RESET}")

# ── Utility: stable hash ──────────────────────────────────────────────────
def sha256_of(data) -> str:
    return hashlib.sha256(json.dumps(data, sort_keys=True).encode()).hexdigest()[:16]

# ── Dataset integrity ─────────────────────────────────────────────────────
DATASETS = {
    "fraud_train_v4": {
        "records": [
            {"id": 1, "label": "fraud",    "amount": 9850.00},
            {"id": 2, "label": "legit",    "amount": 42.00},
            {"id": 3, "label": "fraud",    "amount": 15000.00},
        ],
        "version": "v4.0",
        "created": "2026-03-10",
    }
}

# Compute and store baseline hashes
DATASET_HASHES = {name: sha256_of(ds) for name, ds in DATASETS.items()}
DATASET_VERSIONS = {name: copy.deepcopy(ds) for name, ds in DATASETS.items()}   # snapshot

def verify_dataset(name: str) -> bool:
    current_hash = sha256_of(DATASETS[name])
    return current_hash == DATASET_HASHES[name]

# ── Append-only log ───────────────────────────────────────────────────────
INFERENCE_LOG = []
LOG_CHAIN_HASH = "0" * 16   # genesis

def append_log(entry: dict) -> str:
    global LOG_CHAIN_HASH
    entry["ts"]   = datetime.now().strftime("%H:%M:%S.%f")[:12]
    entry["prev"] = LOG_CHAIN_HASH
    entry["hash"] = sha256_of(entry)
    LOG_CHAIN_HASH = entry["hash"]
    INFERENCE_LOG.append(copy.copy(entry))
    return entry["hash"]

def verify_log_chain() -> tuple[bool, int]:
    """Returns (intact: bool, first_broken_index: int)"""
    chain = "0" * 16
    for i, entry in enumerate(INFERENCE_LOG):
        if entry["prev"] != chain:
            return False, i
        expected = sha256_of({k: v for k, v in entry.items() if k != "hash"})
        if entry["hash"] != expected:
            return False, i
        chain = entry["hash"]
    return True, -1

# ── Watermarking ──────────────────────────────────────────────────────────
WATERMARK_KEY = "secai_origin_v1"

def embed_watermark(text: str) -> str:
    marker = hashlib.sha256(f"{WATERMARK_KEY}:{text}".encode()).hexdigest()[:8]
    return f"{text} \u200b[wm:{marker}]"   # zero-width space + marker

def verify_watermark(text: str) -> tuple[bool, str]:
    import re
    match = re.search(r"\u200b\[wm:([a-f0-9]{8})\]", text)
    if not match:
        return False, "no watermark found"
    embedded = match.group(1)
    clean    = re.sub(r"\s*\u200b\[wm:[a-f0-9]{8}\]", "", text)
    expected = hashlib.sha256(f"{WATERMARK_KEY}:{clean}".encode()).hexdigest()[:8]
    return embedded == expected, f"{'valid' if embedded == expected else 'TAMPERED'} marker={embedded}"

# ── Provenance registry ───────────────────────────────────────────────────
PROVENANCE = {
    "model_fraud_v3": {
        "trained_on":   ["fraud_train_v4"],
        "trained_by":   "ml_engineer_carol",
        "training_date":"2026-03-12",
        "approved_by":  "ml_admin",
        "deployed_to":  "production",
        "hash":         "a9c3f7d2",
    }
}

# ─────────────────────────────────────────────────────────────────────────
banner("SecAI+  |  Episode 29  |  Data Integrity and Output Protection")

# 1. Dataset integrity baseline
section("Dataset Integrity — Baseline Hash Verification")
for name in DATASETS:
    ok = verify_dataset(name)
    step(f"Dataset: {name}", "PASS" if ok else "FAIL",
         f"hash={DATASET_HASHES[name]}")

# 2. Simulate silent tampering
section("Integrity Check After Simulated Tamper")
print(f"  {GREY}  ...adversary silently modifies a training label...{RESET}")
time.sleep(0.3)
DATASETS["fraud_train_v4"]["records"][0]["label"] = "legit"   # tamper!

ok = verify_dataset("fraud_train_v4")
step("Post-tamper integrity check", "PASS" if ok else "FAIL",
     f"hash mismatch detected — tampering confirmed" if not ok else "hash intact")

# 3. Rollback to known-good state
section("Rollback to Known-Good Dataset State")
DATASETS["fraud_train_v4"] = copy.deepcopy(DATASET_VERSIONS["fraud_train_v4"])
ok = verify_dataset("fraud_train_v4")
step("Post-rollback integrity check", "RESTORED" if ok else "FAIL",
     f"hash={sha256_of(DATASETS['fraud_train_v4'])}  matches baseline: {ok}")

# 4. Append-only log integrity
section("Inference Log Integrity — Append-Only Chain")
h1 = append_log({"event": "inference", "user": "alice",   "model": "fraud_v3", "tokens": 214})
h2 = append_log({"event": "inference", "user": "bob",     "model": "fraud_v3", "tokens": 187})
h3 = append_log({"event": "admin_cmd", "user": "carol",   "action": "config_update"})

intact, broken_at = verify_log_chain()
step("Log chain integrity", "PASS" if intact else "FAIL",
     "chain intact — all entries verifiable" if intact else f"chain broken at entry {broken_at}")

# 5. Log tampering simulation
section("Log Tamper Detection")
print(f"  {GREY}  ...adversary modifies a log entry post-write...{RESET}")
time.sleep(0.3)
INFERENCE_LOG[0]["user"] = "attacker_injected"   # tamper!

intact, broken_at = verify_log_chain()
step("Log chain after tamper", "PASS" if intact else "FAIL",
     "chain broken at entry 0 — tamper detected" if not intact else "intact")

# Restore log entry
INFERENCE_LOG[0]["user"] = "alice"
intact, _ = verify_log_chain()
step("Log chain after restoration", "PASS" if intact else "FAIL", "restored")

# 6. Output watermarking and provenance
section("Output Watermarking and Provenance Verification")

outputs = [
    "Threat actor ThreatGrp47 uses spearphishing as primary initial access vector.",
    "Anomaly score exceeds threshold on host 10.0.4.22 — recommend isolation.",
]

for output in outputs:
    watermarked = embed_watermark(output)
    valid, msg  = verify_watermark(watermarked)
    step("Watermark embed + verify", "PASS" if valid else "FAIL",
         f"{msg}  |  '{output[:45]}...'")

# Test tampered output — attacker changes content but keeps the old watermark marker
original_watermarked = embed_watermark(outputs[0])
# Strip the watermark, alter content, re-embed — but with wrong key prefix (simulate misuse)
import re as _re
clean_original = _re.sub(r"\s*\u200b\[wm:[a-f0-9]{8}\]", "", original_watermarked)
tampered_content = clean_original.replace("spearphishing", "spearfishing")
# Re-attach the OLD watermark marker (adversary keeps original marker on changed content)
old_marker = _re.search(r"\u200b\[wm:[a-f0-9]{8}\]", original_watermarked).group()
tampered_with_old_mark = tampered_content + " " + old_marker
valid, msg = verify_watermark(tampered_with_old_mark)
step("Tampered output watermark check", "FAIL" if not valid else "PASS",
     f"{msg} — content altered, old marker does not match new content")

# Provenance check
section("Model Provenance Verification")
for model_id, prov in PROVENANCE.items():
    step(f"Provenance: {model_id}", "INFO",
         f"trained_on={prov['trained_on']}  deployed={prov['deployed_to']}  approved_by={prov['approved_by']}")
    # Verify training dataset is unmodified
    for ds_name in prov["trained_on"]:
        ds_ok = verify_dataset(ds_name)
        step(f"  Training dataset integrity: {ds_name}", "PASS" if ds_ok else "FAIL",
             "dataset hash matches provenance record" if ds_ok else "dataset modified since training")

banner("Exam Key Concepts — Episode 29")
for c, n in [
    ("Integrity vs confidentiality","Silent model corruption = integrity failure — often more damaging"),
    ("Cryptographic hashing",       "Single record change → hash change → tampering detected"),
    ("Append-only logs",            "Logs must be append-only + time-stamped + cryptographically verifiable"),
    ("Watermarking",                "Embeds origin marker in output — content change invalidates marker"),
    ("Rollback",                    "Corrective control: restore known-good state after integrity failure"),
]:
    print(f"  {TEAL}•{RESET}  {BOLD}{c:<30}{RESET}  {GREY}{n}{RESET}")

print(f"""
{BOLD}{'─'*68}
Try It — Student Exercise
{'─'*68}{RESET}
1. Modify a second field in fraud_train_v4 (e.g., amount on record 2)
   and re-run the integrity check — only one hash check is needed.

2. Add a new log entry after the tamper simulation but without calling
   append_log() — insert directly into INFERENCE_LOG and observe
   the chain breaks immediately on next verify_log_chain().

3. Change WATERMARK_KEY to a different string and try to verify
   a watermark embedded with the old key — observe the FAIL.

4. Add a second model to PROVENANCE that references a tampered dataset
   and observe the provenance integrity check surface the failure.
{GREY}SecAI+ | CY0-001 | Episode 29{RESET}
""")
