from aegis.diagnosis import diagnose
from aegis.domain import IncidentRequest, RiskLevel


def test_rate_limit_is_low_risk_with_retry_budget() -> None:
    result = diagnose(
        IncidentRequest(service="checkout", statusCode=429, errorMessage="Rate limit exceeded")
    )
    assert result.category == "rate_limit"
    assert result.strategy == "bounded_exponential_backoff"
    assert result.risk is RiskLevel.LOW


def test_authentication_failure_is_blocked() -> None:
    result = diagnose(
        IncidentRequest(service="checkout", statusCode=401, errorMessage="Unauthorized")
    )
    assert result.category == "authentication_failure"
    assert result.risk is RiskLevel.BLOCKED


def test_schema_repair_requires_approval() -> None:
    result = diagnose(
        IncidentRequest(
            service="assistant",
            responseBody='{"answer":"hello"}',
            expectedSchema=["answer", "confidence"],
        )
    )
    assert result.category == "schema_mismatch"
    assert result.risk is RiskLevel.MEDIUM

