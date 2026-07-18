from __future__ import annotations

import json

from .domain import Diagnosis, IncidentRequest, RiskLevel


def diagnose(request: IncidentRequest) -> Diagnosis:
    message = request.error_message.lower()
    body = request.response_body.strip()

    if request.status_code in {401, 403} or "unauthorized" in message or "credential" in message:
        return Diagnosis(
            category="authentication_failure",
            confidence=0.99,
            root_cause="The upstream request was rejected by its authentication boundary.",
            strategy="credential_escalation",
            risk=RiskLevel.BLOCKED,
            evidence=[f"status_code={request.status_code}"],
        )

    if request.status_code == 429 or "rate limit" in message:
        return Diagnosis(
            category="rate_limit",
            confidence=0.97,
            root_cause="The upstream service is throttling requests.",
            strategy="bounded_exponential_backoff",
            risk=RiskLevel.LOW if request.attempt < 3 else RiskLevel.BLOCKED,
            evidence=[f"status_code={request.status_code}", f"attempt={request.attempt}"],
        )

    if request.status_code == 408 or "timeout" in message or (request.latency_ms or 0) > 8_000:
        return Diagnosis(
            category="timeout",
            confidence=0.94,
            root_cause="The upstream request exceeded the expected response window.",
            strategy="bounded_timeout_retry",
            risk=RiskLevel.LOW if request.attempt < 3 else RiskLevel.BLOCKED,
            evidence=[f"latency_ms={request.latency_ms}"],
        )

    if body:
        try:
            parsed = json.loads(body)
        except json.JSONDecodeError:
            if "{" in body and "}" in body:
                return Diagnosis(
                    category="malformed_json",
                    confidence=0.92,
                    root_cause="A valid JSON object appears to be wrapped in non-JSON text.",
                    strategy="extract_and_validate_json",
                    risk=RiskLevel.LOW,
                    evidence=["response_body_failed_json_parse"],
                )
        else:
            if isinstance(parsed, dict):
                missing = [field for field in request.expected_schema if field not in parsed]
                if missing:
                    return Diagnosis(
                        category="schema_mismatch",
                        confidence=0.96,
                        root_cause=(
                            f"The response is missing required fields: {', '.join(missing)}."
                        ),
                        strategy="nullable_schema_repair",
                        risk=RiskLevel.MEDIUM,
                        evidence=[f"missing_fields={','.join(missing)}"],
                    )

    if not body:
        return Diagnosis(
            category="empty_response",
            confidence=0.91,
            root_cause="The upstream service returned no usable response body.",
            strategy="controlled_fallback",
            risk=RiskLevel.LOW,
            evidence=["response_body_empty"],
        )

    return Diagnosis(
        category="unknown",
        confidence=0.35,
        root_cause="The available evidence does not support a safe automated diagnosis.",
        strategy="manual_investigation",
        risk=RiskLevel.BLOCKED,
        evidence=[],
    )
