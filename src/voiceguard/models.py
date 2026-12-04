from datetime import datetime, timezone
from typing import Literal
from pydantic import BaseModel, Field, field_validator


class AuditRequest(BaseModel):
    call_id: str | None = Field(default=None, min_length=1, max_length=128)
    transcript: str = Field(min_length=1, max_length=100_000)
    agent_id: str | None = Field(default=None, max_length=128)
    channel: Literal["voice", "simulation", "unknown"] = "unknown"

    @field_validator("transcript")
    @classmethod
    def transcript_not_blank(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("transcript must not be blank")
        return value


class BatchRequest(BaseModel):
    calls: list[AuditRequest] = Field(min_length=1, max_length=5000)
    max_workers: int = Field(default=8, ge=1, le=32)


class Finding(BaseModel):
    rule_id: str
    category: str
    severity: Literal["low", "medium", "high", "critical"]
    confidence: float = Field(ge=0.0, le=1.0)
    evidence: str
    recommendation: str


class InvariantResult(BaseModel):
    invariant_id: str
    passed: bool
    detail: str


class AuditResult(BaseModel):
    call_id: str
    agent_id: str | None
    channel: str
    audited_at: datetime
    policy_version: str
    safe_transcript: str
    risk_score: int = Field(ge=0, le=100)
    decision: Literal["pass", "review", "block"]
    findings: list[Finding]
    invariants: list[InvariantResult]
    invariant_passed: bool
