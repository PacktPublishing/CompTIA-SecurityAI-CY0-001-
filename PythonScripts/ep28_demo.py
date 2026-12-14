#!/usr/bin/env python3
"""
SecAI+ CY0-001 | Episode 28 Demo
Data Safety Controls: Masking, Redaction, Classification, Minimization
───────────────────────────────────────────────────────────────────────
Demonstrates classification tagging, static/dynamic masking,
tokenization, redaction, retention policy enforcement, and
governance monitoring for data safety compliance.
"""

import re, time, hashlib, random
from datetime import datetime, timedelta

RESET  = "\033[0m";  BOLD   = "\033[1m"
TEAL   = "\033[36m"; BLUE   = "\033[34m"
GREEN  = "\033[32m"; YELLOW = "\033[33m"
RED    = "\033[31m"; GREY   = "\033[90m"

def banner(t):
    print(f"\n{BOLD}{TEAL}{'─'*68}\n  {t}\n{'─'*68}{RESET}")

def step(label, status, detail=""):
    icons = {"PASS":f"{GREEN}[PASS]{RESET}", "WARN":f"{YELLOW}[WARN]{RESET}",
             "FAIL":f"{RED}[FAIL]{RESET}", "INFO":f"{BLUE}[INFO]{RESET}"}
    icon = icons.get(status, icons["INFO"])
    print(f"  {icon}  {label:<40}  {GREY}{detail}{RESET}")
    time.sleep(0.04)

def section(t):
    print(f"\n{BOLD}{BLUE}▶  {t}{RESET}")

# ── Classification patterns ───────────────────────────────────────────────
SENSITIVE_PATTERNS = {
    "ssn":       (r"\b\d{3}-\d{2}-\d{4}\b",              "restricted"),
    "credit_card":(r"\b\d{4}[- ]?\d{4}[- ]?\d{4}[- ]?\d{4}\b","restricted"),
    "email":     (r"\b[\w.+-]+@[\w-]+\.[a-zA-Z]{2,}\b",  "confidential"),
    "phone":     (r"\b\+?1?[-. ]?\(?\d{3}\)?[-. ]?\d{3}[-. ]?\d{4}\b","confidential"),
    "ip_internal":(r"\b10\.\d{1,3}\.\d{1,3}\.\d{1,3}\b", "internal"),
    "api_key":   (r"\b[A-Za-z0-9]{32,}\b",               "restricted"),
}

def classify_record(text: str) -> tuple[str, list]:
    """Returns (highest_sensitivity, list_of_detected_types)"""
    order = ["public", "internal", "confidential", "restricted"]
    detected = []
    max_level = "public"
    for dtype, (pat, level) in SENSITIVE_PATTERNS.items():
        if re.search(pat, text):
            detected.append(dtype)
            if order.index(level) > order.index(max_level):
                max_level = level
    return max_level, detected

# ── Masking / redaction functions ─────────────────────────────────────────
TOKEN_VAULT = {}  # tokenization store

def static_mask(text: str) -> str:
    """Permanently replace sensitive values."""
    text = re.sub(r"\b\d{3}-\d{2}-\d{4}\b", "***-**-****", text)
    text = re.sub(r"\b\d{4}[- ]?\d{4}[- ]?\d{4}[- ]?\d{4}\b", "**** **** **** ****", text)
    text = re.sub(r"\b[\w.+-]+@[\w-]+\.[a-zA-Z]{2,}\b", "user@[MASKED]", text)
    text = re.sub(r"\b\+?1?[-. ]?\(?\d{3}\)?[-. ]?\d{3}[-. ]?\d{4}\b", "+1-[MASKED]", text)
    return text

def dynamic_mask(text: str, role: str) -> str:
    """Hide at runtime based on role; underlying data unchanged."""
    if role in ("analyst", "public"):
        return static_mask(text)
    return text  # privileged roles see original

def tokenize(value: str) -> str:
    """Replace identifier with reversible token."""
    token = "TKN_" + hashlib.sha256(value.encode()).hexdigest()[:10].upper()
    TOKEN_VAULT[token] = value
    return token

def redact_document(text: str, redact_types: list) -> str:
    """Remove sensitive content entirely."""
    result = text
    for dtype in redact_types:
        pat, _ = SENSITIVE_PATTERNS[dtype]
        result = re.sub(pat, "[REDACTED]", result)
    return result

# ── Retention policy ──────────────────────────────────────────────────────
RETENTION_POLICIES = {
    "public":       {"max_days": 3650},   # 10 years
    "internal":     {"max_days": 730},    # 2 years
    "confidential": {"max_days": 365},    # 1 year
    "restricted":   {"max_days": 90},     # 90 days
}

def check_retention(sensitivity: str, record_age_days: int) -> tuple[bool, str]:
    limit = RETENTION_POLICIES[sensitivity]["max_days"]
    if record_age_days > limit:
        return False, f"age {record_age_days}d exceeds {limit}d limit for {sensitivity}"
    return True, f"within {limit}d retention limit"

# ── Test data records ─────────────────────────────────────────────────────
TEST_RECORDS = [
    {"id": "rec_001", "content": "Customer John Smith, SSN 123-45-6789, email john@example.com",
     "age_days": 120, "purpose": "fraud_analysis"},
    {"id": "rec_002", "content": "Network anomaly detected on 10.0.2.45 — high risk",
     "age_days": 45,  "purpose": "soc_triage"},
    {"id": "rec_003", "content": "API key: AbCdEfGhIjKlMnOpQrStUvWxYz1234567890",
     "age_days": 200, "purpose": "credential_audit"},
    {"id": "rec_004", "content": "Threat intel report — malware C2 domains noted",
     "age_days": 700, "purpose": "threat_analysis"},
    {"id": "rec_005", "content": "Credit card 4111 1111 1111 1111 — charge $99.99",
     "age_days": 100, "purpose": "billing_archive"},
]

banner("SecAI+  |  Episode 28  |  Data Safety Controls Pipeline")

all_results = []

for rec in TEST_RECORDS:
    print(f"\n{BOLD}Record {rec['id']}  |  age={rec['age_days']}d  |  purpose={rec['purpose']}{RESET}")
    print(f"  {GREY}Original: \"{rec['content'][:72]}{'...' if len(rec['content'])>72 else ''}\"{RESET}")

    # Step 1: Classification
    sensitivity, detected = classify_record(rec["content"])
    step("Classification",
         "INFO" if sensitivity == "public" else "WARN" if sensitivity == "internal" else "FAIL"
         if sensitivity == "restricted" else "WARN",
         f"sensitivity={sensitivity}  detected={detected if detected else 'none'}")

    # Step 2: Retention check
    ok, msg = check_retention(sensitivity, rec["age_days"])
    step("Retention policy", "PASS" if ok else "FAIL", msg)
    all_results.append("PASS" if ok else "FAIL")

    # Step 3: Masking (static)
    masked = static_mask(rec["content"])
    changed = masked != rec["content"]
    step("Static masking", "PASS" if changed else "INFO",
         f"'{masked[:60]}'" if changed else "no PII patterns matched")
    all_results.append("PASS" if changed or not detected else "WARN")

    # Step 4: Tokenization of first email or SSN found
    token_val = None
    for dtype, (pat, _) in SENSITIVE_PATTERNS.items():
        m = re.search(pat, rec["content"])
        if m and dtype in ("email", "ssn"):
            token_val = tokenize(m.group())
            step("Tokenization", "INFO",
                 f"'{m.group()[:20]}' → {token_val}")
            break

    # Step 5: Redaction for high-sensitivity records
    if sensitivity in ("restricted", "confidential") and detected:
        redacted = redact_document(rec["content"], detected)
        step("Redaction", "PASS",
             f"'{redacted[:60]}'")

section("Governance Monitoring — Unclassified Data Detection")
for rec in TEST_RECORDS:
    sensitivity, detected = classify_record(rec["content"])
    if detected and sensitivity == "public":
        step(f"Unclassified PII in {rec['id']}", "FAIL",
             "sensitive patterns detected but classification = public")
        all_results.append("FAIL")
    elif not detected:
        step(f"Classification scan: {rec['id']}", "PASS", "no sensitive patterns")
        all_results.append("PASS")
    else:
        step(f"Classification scan: {rec['id']}", "PASS",
             f"sensitivity={sensitivity} correctly tagged")
        all_results.append("PASS")

banner("Summary")
n_pass = all_results.count("PASS"); n_warn = all_results.count("WARN"); n_fail = all_results.count("FAIL")
print(f"  {GREEN}PASS{RESET}  {n_pass}/{len(all_results)}")
print(f"  {YELLOW}WARN{RESET}  {n_warn}/{len(all_results)}")
print(f"  {RED}FAIL{RESET}  {n_fail}/{len(all_results)}")

print(f"\n  Token vault ({len(TOKEN_VAULT)} entries):")
for tok, val in TOKEN_VAULT.items():
    print(f"    {TEAL}{tok}{RESET} → {GREY}{val[:30]}{RESET}")

print(f"\n{BOLD}{TEAL}Exam Key Concepts — Episode 28{RESET}")
for c, n in [
    ("Minimization vs encryption", "Minimization reduces what exists; encryption protects what exists"),
    ("Static vs dynamic masking",  "Static = permanent; dynamic = runtime only; tokenization = reversible"),
    ("Classification at ingestion","Regulated data entering unlabeled = classification policy failure"),
    ("Retention limits",           "No retention limit for sensitive data = minimization violation"),
    ("Governance monitoring",      "Classification drift and masking failures require active detection"),
]:
    print(f"  {TEAL}•{RESET}  {BOLD}{c:<30}{RESET}  {GREY}{n}{RESET}")

print(f"""
{BOLD}{'─'*68}
Try It — Student Exercise
{'─'*68}{RESET}
1. Add a new record with an internal IP (10.x.x.x) and age_days=800.
   Observe the retention FAIL for "internal" sensitivity (>730d limit).

2. Extend dynamic_mask() to show masked output for "soc" role but
   original for "admin" role — demonstrate runtime-only masking.

3. Add a new SENSITIVE_PATTERNS entry for  r"IBAN\s?[A-Z]{{2}}\d{{2}}[\w\s]{{11,30}}"
   and create a test record that triggers it.

4. Lower restricted retention to 30 days — how many records now fail?
{GREY}SecAI+ | CY0-001 | Episode 28{RESET}
""")
