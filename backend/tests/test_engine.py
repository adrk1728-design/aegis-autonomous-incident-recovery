from pathlib import Path

import pytest

from aegis.domain import ActionResult, IncidentRequest, IncidentState
from aegis.engine import IncidentEngine
from aegis.recovery import RecoveryExecutor
from aegis.store import IncidentStore


class SuccessfulRetryExecutor(RecoveryExecutor):
    async def execute(self, incident):  # type: ignore[no-untyped-def]
        return ActionResult(
            success=True,
            action="bounded_exponential_backoff",
            attempts=3,
            status_code=200,
            output={"answer": "recovered", "confidence": 0.98},
        )


@pytest.mark.asyncio
async def test_incident_is_only_recovered_after_verification(tmp_path: Path) -> None:
    engine = IncidentEngine(
        IncidentStore(tmp_path / "test.db"), executor=SuccessfulRetryExecutor()
    )
    incident = await engine.create(
        IncidentRequest(
            service="checkout",
            statusCode=429,
            errorMessage="Rate limit exceeded",
            targetUrl="http://demo:9000/unstable/rate-limit",
            expectedSchema=["answer", "confidence"],
        ),
        "retry-case",
    )
    assert incident.state is IncidentState.RECOVERED
    assert incident.action_result is not None
    assert incident.action_result.attempts == 3


@pytest.mark.asyncio
async def test_idempotency_prevents_duplicate_execution(tmp_path: Path) -> None:
    engine = IncidentEngine(IncidentStore(tmp_path / "test.db"))
    payload = IncidentRequest(service="assistant", responseBody="")
    first = await engine.create(payload, "same-operation")
    second = await engine.create(payload, "same-operation")
    assert first.id == second.id
    assert len(first.timeline) == len(second.timeline)


@pytest.mark.asyncio
async def test_schema_repair_waits_for_approval(tmp_path: Path) -> None:
    engine = IncidentEngine(IncidentStore(tmp_path / "test.db"))
    incident = await engine.create(
        IncidentRequest(
            service="assistant",
            responseBody='{"answer":"hello"}',
            expectedSchema=["answer", "confidence"],
        ),
        "schema-case",
    )
    assert incident.state is IncidentState.APPROVAL_REQUIRED

    approved = await engine.approve(incident.id)
    assert approved is not None
    assert approved.state is IncidentState.RECOVERED
    assert approved.action_result.output["confidence"] is None

