import re


# ==========================================
# PII patterns
# ==========================================

PATTERNS = {

    "email": r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",

    "phone": r"\b(?:\+91[-\s]?)?[6-9]\d{9}\b",

    "employee_id": r"\bEMP[-_]?\d{3,}\b",

}


# ==========================================
# Detect PII
# ==========================================

def detect_pii(text):

    detected = []

    for pii_type, pattern in PATTERNS.items():

        if re.search(pattern, text, re.IGNORECASE):

            detected.append(pii_type)

    return detected


# ==========================================
# Redact PII
# ==========================================

def redact_pii(text):

    for pii_type, pattern in PATTERNS.items():

        text = re.sub(
            pattern,
            f"[REDACTED {pii_type.upper()}]",
            text,
            flags=re.IGNORECASE
        )

    return text