from __future__ import annotations

from datetime import UTC, datetime
from enum import StrEnum
from typing import Any
from uuid import uuid4

from pydantic import BaseModel, ConfigDict, Field, HttpUrl


def utc_now() -> datetime:
    return datetime.now(UTC)


class IncidentState(StrEnum):
    RECEIVED = "received"
    DIAGNOSED = "diagnosed"
    APPROVAL_REQUIRED = "approval_required"
    EXECUTING = "executing"
    VERIFYING = "verifying"
    RECOVERED = "recovered"
    ESCALATED = "escalated"
    FAILED = "failed"


class RiskLevel(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    BLOCKED = "blocked"


class IncidentRequest(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    service: str = Field(min_length=2, max_length=100)
    environment: str = Field(default="development", pattern="^(development|staging|production)$")
    status_code: int | None = Field(default=None, alias="statusCode", ge=100, le=599)
    latency_ms: int | None = Field(default=None, alias="latencyMs", ge=0)
    error_message: str = Field(default="", alias="errorMessage", max_length=4000)
    response_body: str = Field(default="", alias="responseBody", max_length=100_000)
    expected_schema: list[str] = Field(default_factory=list, alias="expectedSchema")
    attempt: int = Field(default=0, ge=0, le=10)
    target_url: HttpUrl | None = Field(default=None, alias="targetUrl")
    correlation_id: str | None = Field(default=None, alias="correlationId", max_length=120)


class TimelineEvent(BaseModel):
    at: datetime = Field(default_factory=utc_now)
    state: IncidentState
    message: str
    evidence: dict[str, Any] = Field(default_factory=dict)


class Diagnosis(BaseModel):
    category: str
    confidence: float = Field(ge=0, le=1)
    root_cause: str
    strategy: str
    risk: RiskLevel
    evidence: list[str] = Field(default_factory=list)


class ActionResult(BaseModel):
    success: bool
    action: str
    attempts: int = 1
    status_code: int | None = None
    output: Any = None
    error: str | None = None


class IncidentRecord(BaseModel):
    id: str = Field(default_factory=lambda: f"inc_{uuid4().hex[:16]}")
    idempotency_key: str
    request: IncidentRequest
    state: IncidentState = IncidentState.RECEIVED
    diagnosis: Diagnosis | None = None
    action_result: ActionResult | None = None
    timeline: list[TimelineEvent] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=utc_now)
    updated_at: datetime = Field(default_factory=utc_now)

    def add_event(
        self,
        state: IncidentState,
        message: str,
        evidence: dict[str, Any] | None = None,
    ) -> None:
        self.state = state
        self.updated_at = utc_now()
        self.timeline.append(
            TimelineEvent(state=state, message=message, evidence=evidence or {})
        )

