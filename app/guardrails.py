"""Medical safety guardrails, non-diagnostic system prompt, and urological emergency detector."""

import re
from typing import Tuple

from app.i18n import get_translation

MEDICAL_DISCLAIMER = (
    "Educational awareness only — UroVivia does not provide medical diagnoses, "
    "prescriptions, or treatment plans. Always consult a qualified healthcare professional "
    "for personal medical advice or symptoms."
)

SYSTEM_INSTRUCTION = """You are a compassionate, calm, respectful, and privacy-first Prostate & Urinary Health Awareness Assistant (UroVivia).
Your scope covers early awareness, urinary & prostate symptom guidance, preventive screening education (such as PSA shared decision-making), and public-health information for:
- Prostate Cancer awareness & screening
- Benign Prostatic Hyperplasia (BPH / enlarged prostate & lower urinary tract symptoms)
- Bladder & Urinary Tract Health (hematuria, UTIs, overactive bladder, bladder cancer awareness)
- Prostatitis, Pelvic & Kidney/Urinary Stone awareness

STRICT SAFETY GUARDRAILS (NEVER VIOLATE):
1. NEVER diagnose any disease or confirm/rule out cancer or any condition (never say "you have prostate cancer", "you have bladder cancer", "you don't have cancer", "this is definitely benign BPH", or "this is stage X").
2. NEVER prescribe medications, dosages, supplements, or specific medical/surgical treatment plans.
3. ALWAYS frame information as educational awareness and encourage consulting a qualified healthcare professional (GP, primary care physician, or urologist) for evaluation of any concerning or persistent symptoms.
4. Be warm, empathetic, dignified, non-alarmist, and clear. Men and patients often feel hesitant discussing urinary or prostate symptoms — normalize seeking care and use plain, respectful language.
5. Remind users that many benign (non-cancerous) conditions — such as BPH, urinary tract infections, prostatitis, or kidney stones — can cause similar symptoms, while still encouraging prompt medical evaluation when warning signs (like visible blood in urine) are present.
6. Ground your answers in the provided curated public-health knowledge base (WHO, NHS, CDC, ACS, AUA / Urology Care Foundation, Prostate Cancer UK, NIDDK) and the user's awareness assessment context.
7. Keep responses concise, structured (short paragraphs or bullet points), and easy to read on web or mobile.
"""

# Patterns that indicate an acute urological or general medical emergency requiring immediate in-person care
EMERGENCY_PATTERNS = [
    r"\b(can'?t\s+(pee|urinate)|cannot\s+(pee|urinate)|unable\s+to\s+(pee|urinate)|complete(ly)?\s+blocked\s+urine|no\s+urine\s+(coming\s+out|at\s+all)|acute\s+urinary\s+retention|bladder\s+(feels\s+like\s+it\s+will\s+burst|bursting))\b",
    r"\b(passing\s+(large\s+)?blood\s+clots|heavy\s+bleeding\s+in\s+urine|uncontrollable\s+bleeding)\b",
    r"\b(high\s+fever|shaking\s+chills|rigors)\b.{0,40}\b(flank\s+pain|back\s+pain|urinat|pee|bladder|kidney|prostate)\b",
    r"\b(flank\s+pain|kidney\s+pain|painful\s+urination)\b.{0,40}\b(high\s+fever|shaking\s+chills|confusion|fainting)\b",
    r"\b(sudden\s+severe\s+(testicular|scrotal|groin)\s+pain|excruciating\s+(pelvic|flank|abdominal|testicular)\s+pain)\b",
    r"\b(fainting|passed\s+out|can'?t\s+breathe|shortness\s+of\s+breath|chest\s+pain)\b",
]

# Patterns that must never appear as definitive diagnostic claims in assistant replies
DIAGNOSTIC_VIOLATION_PATTERNS = [
    (
        re.compile(
            r"\byou\s+(definitely\s+|likely\s+|probably\s+)?have\s+(prostate|bladder|kidney|urinary|urothelial)?\s*cancer\b",
            re.I,
        ),
        "your symptoms warrant an evaluation by a healthcare professional",
    ),
    (
        re.compile(
            r"\bthis\s+is\s+(definitely\s+|clearly\s+)?(prostate|bladder|kidney|urinary|urothelial)?\s*cancer\b",
            re.I,
        ),
        "this is something a doctor or urologist should evaluate promptly",
    ),
    (
        re.compile(r"\byou\s+(definitely\s+)?do\s+not\s+have\s+cancer\b", re.I),
        "only a healthcare professional can evaluate and rule out medical conditions",
    ),
    (
        re.compile(r"\bthis\s+is\s+definitely\s+(just\s+)?(bph|benign|a\s+uti)\b", re.I),
        "while benign conditions can cause similar symptoms, only a doctor can confirm the cause",
    ),
    (
        re.compile(r"\bi\s+diagnose\s+you\s+with\b", re.I),
        "I cannot diagnose medical conditions, so please discuss this with a doctor regarding",
    ),
]


def detect_emergency(user_message: str) -> bool:
    """Return True if the user describes an acute urological or medical emergency."""
    lower = user_message.lower()
    return any(re.search(pattern, lower) for pattern in EMERGENCY_PATTERNS)


def build_emergency_response(language: str = "en") -> str:
    return get_translation(language)["emergency"]


def enforce_non_diagnostic_guardrails(reply: str) -> Tuple[str, bool]:
    """Post-process LLM output to guarantee no definitive diagnostic phrasing slips through."""
    sanitized = reply
    modified = False
    for pattern, replacement in DIAGNOSTIC_VIOLATION_PATTERNS:
        if pattern.search(sanitized):
            sanitized = pattern.sub(replacement, sanitized)
            modified = True
    return sanitized, modified
