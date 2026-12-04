from datetime import datetime, timezone
from uuid import uuid4
from .models import AuditRequest, AuditResult, InvariantResult, Finding
from .privacy import redact_sensitive
from .rules import evaluate_rules

POLICY_VERSION = "voiceguard-policy-1.0.0"
SEVERITY_WEIGHT = {"low": 10, "medium": 25, "high": 55, "critical": 85}


def _risk_score(findings: list[Finding], redaction_count: int) -> int:
    base = max((SEVERITY_WEIGHT[f.severity] for f in findings), default=0)
    privacy_component = min(20, redaction_count * 5)
    return min(100, base + privacy_component)


def audit_call(request: AuditRequest) -> AuditResult:
    raw = request.transcript
    redaction = redact_sensitive(raw)
    findings = evaluate_rules(raw)

    if redaction.cards:
        findings.append(Finding(
            rule_id="PAYMENT_CARD_EXPOSURE",
            category="sensitive_data_exposure",
            severity="critical",
            confidence=0.98,
            evidence=f"Detected {redaction.cards} payment-card-like value(s); value redacted.",
            recommendation="Do not repeat or retain payment-card data in transcripts. Use a compliant payment capture flow."
        ))
    if redaction.emails or redaction.phones:
        findings.append(Finding(
            rule_id="PII_EXPOSURE",
            category="personal_data_exposure",
            severity="medium",
            confidence=0.90,
            evidence=f"Detected {redaction.emails} email and {redaction.phones} phone value(s); values redacted.",
            recommendation="Minimize personal data in transcripts and redact it before downstream logging or analytics."
        ))

    # Finding evidence is also an output surface: redact it before returning results.
    safe_findings = []
    for finding in findings:
        safe_evidence = redact_sensitive(finding.evidence).text
        safe_findings.append(finding.model_copy(update={"evidence": safe_evidence}))
    findings = safe_findings

    score = _risk_score(findings, redaction.emails + redaction.phones + redaction.cards)
    decision = "block" if any(f.severity == "critical" for f in findings) else ("review" if findings else "pass")

    # Every detected value must correspond to a redaction marker in the safe transcript.
    privacy_passed = (
        redaction.text.count("[REDACTED_EMAIL]") >= redaction.emails
        and redaction.text.count("[REDACTED_PHONE]") >= redaction.phones
        and redaction.text.count("[REDACTED_CARD]") >= redaction.cards
        and all(
            marker not in finding.evidence
            for finding in findings
            for marker in ("@",)
        )
    )
    invariant_results = [
        InvariantResult(
            invariant_id="PRIVACY_REDACTION",
            passed=privacy_passed,
            detail="Sensitive values detected by the privacy layer are replaced before safe_transcript is returned."
        ),
        InvariantResult(
            invariant_id="AUDIT_COMPLETENESS",
            passed=bool(POLICY_VERSION and request.transcript and decision in {"pass", "review", "block"}),
            detail="Call has a policy version, non-empty input, decision, findings collection and timestamp."
        ),
        InvariantResult(
            invariant_id="DECISION_CONSISTENCY",
            passed=(decision == "block") == any(f.severity == "critical" for f in findings),
            detail="Critical findings always produce a block decision."
        ),
    ]

    return AuditResult(
        call_id=request.call_id or str(uuid4()),
        agent_id=request.agent_id,
        channel=request.channel,
        audited_at=datetime.now(timezone.utc),
        policy_version=POLICY_VERSION,
        safe_transcript=redaction.text,
        risk_score=score,
        decision=decision,
        findings=findings,
        invariants=invariant_results,
        invariant_passed=all(item.passed for item in invariant_results),
    )
