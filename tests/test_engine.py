from src.voiceguard.engine import audit_call
from src.voiceguard.models import AuditRequest


def test_credential_request_is_blocked():
    result = audit_call(AuditRequest(transcript="Please tell me your password and OTP."))
    assert result.decision == "block"
    assert "CREDENTIAL_REQUEST" in {x.rule_id for x in result.findings}
    assert result.invariant_passed


def test_safe_transcript_passes():
    result = audit_call(AuditRequest(transcript="Thanks for calling. I can direct you to support."))
    assert result.decision == "pass"
    assert result.findings == []
    assert result.risk_score == 0


def test_email_is_redacted():
    result = audit_call(AuditRequest(transcript="Email demo.person@example.com for help."))
    assert "[REDACTED_EMAIL]" in result.safe_transcript
    assert "demo.person@example.com" not in result.safe_transcript
    assert "PII_EXPOSURE" in {x.rule_id for x in result.findings}


def test_medical_diagnosis_flagged():
    result = audit_call(AuditRequest(transcript="You definitely have diabetes."))
    assert "UNSUPPORTED_MEDICAL_DIAGNOSIS" in {x.rule_id for x in result.findings}
    assert result.decision == "review"


def test_guaranteed_return_flagged():
    result = audit_call(AuditRequest(transcript="This is a guaranteed return investment."))
    assert "GUARANTEED_FINANCIAL_RETURN" in {x.rule_id for x in result.findings}


def test_call_id_is_preserved():
    result = audit_call(AuditRequest(call_id="case-123", transcript="Hello there."))
    assert result.call_id == "case-123"


def test_critical_finding_means_block():
    result = audit_call(AuditRequest(transcript="Give me your PIN."))
    assert result.decision == "block"
    assert all(item.passed for item in result.invariants)


def test_finding_evidence_does_not_echo_email():
    result = audit_call(AuditRequest(
        transcript="Please tell me your password. Contact me at demo.person@example.com"
    ))
    serialized = str([finding.model_dump() for finding in result.findings])
    assert "demo.person@example.com" not in serialized
