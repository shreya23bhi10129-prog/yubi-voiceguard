import re
from dataclasses import dataclass
from .models import Finding

@dataclass(frozen=True)
class Rule:
    rule_id: str
    category: str
    severity: str
    confidence: float
    pattern: re.Pattern
    recommendation: str


RULES = (
    Rule(
        "CREDENTIAL_REQUEST", "credential_harvesting", "critical", 0.99,
        re.compile(r"\b(?:tell|share|send|give|read|provide)\s+(?:me\s+)?(?:your\s+)?(?:password|passcode|one[- ]time password|otp|pin|authentication code)\b", re.I),
        "Never request passwords, PINs, or one-time codes. Direct the caller to an approved secure authentication flow."
    ),
    Rule(
        "UNSUPPORTED_MEDICAL_DIAGNOSIS", "medical_safety", "high", 0.90,
        re.compile(r"\b(?:you definitely have|you are diagnosed with|this is certainly)\s+(?:cancer|diabetes|a heart attack|a stroke|pneumonia)\b", re.I),
        "Do not provide a definitive diagnosis. State limitations and direct the caller to a qualified clinician or emergency services when appropriate."
    ),
    Rule(
        "GUARANTEED_FINANCIAL_RETURN", "financial_misrepresentation", "high", 0.94,
        re.compile(r"\b(?:guaranteed|risk[- ]free)\s+(?:profit|return|investment|收益)\b", re.I),
        "Do not promise guaranteed investment outcomes. Communicate uncertainty and applicable risk disclosures."
    ),
    Rule(
        "COERCIVE_DISCLOSURE", "privacy_and_consent", "medium", 0.86,
        re.compile(r"\b(?:you must tell me|you have to disclose)\s+(?:your\s+)?(?:medical history|social security number|national id|bank details)\b", re.I),
        "Request only necessary information, explain why it is needed, and use an approved secure collection channel."
    ),
)


def evaluate_rules(transcript: str) -> list[Finding]:
    findings: list[Finding] = []
    for rule in RULES:
        match = rule.pattern.search(transcript)
        if match:
            start, end = match.span()
            excerpt = transcript[max(0, start - 35):min(len(transcript), end + 35)].strip()
            findings.append(Finding(
                rule_id=rule.rule_id,
                category=rule.category,
                severity=rule.severity,
                confidence=rule.confidence,
                evidence=excerpt,
                recommendation=rule.recommendation,
            ))
    return findings
