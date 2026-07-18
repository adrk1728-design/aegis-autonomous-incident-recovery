from __future__ import annotations

import asyncio
import json
from typing import Any

import httpx

from .domain import ActionResult, IncidentRecord


class RecoveryExecutor:
    MAX_RETRIES = 3

    async def execute(self, incident: IncidentRecord) -> ActionResult:
        assert incident.diagnosis is not None
        strategy = incident.diagnosis.strategy

        if strategy in {"bounded_exponential_backoff", "bounded_timeout_retry"}:
            return await self._retry(incident)
        if strategy == "extract_and_validate_json":
            return self._repair_json(incident)
        if strategy == "nullable_schema_repair":
            return self._repair_schema(incident)
        if strategy == "controlled_fallback":
            return self._fallback(incident)
        return ActionResult(success=False, action=strategy, error="Action is not allowlisted")

    async def _retry(self, incident: IncidentRecord) -> ActionResult:
        url = incident.request.target_url
        if url is None:
            return ActionResult(
                success=False,
                action=incident.diagnosis.strategy,
                error="targetUrl is required for an executable retry",
            )

        last_status: int | None = None
        last_error: str | None = None
        async with httpx.AsyncClient(timeout=5.0, trust_env=False) as client:
            for attempt in range(1, self.MAX_RETRIES + 1):
                try:
                    response = await client.get(str(url))
                    last_status = response.status_code
                    if 200 <= response.status_code < 300:
                        try:
                            output: Any = response.json()
                        except ValueError:
                            output = response.text
                        return ActionResult(
                            success=True,
                            action=incident.diagnosis.strategy,
                            attempts=attempt,
                            status_code=response.status_code,
                            output=output,
                        )
                except httpx.HTTPError as exc:
                    last_error = str(exc)
                if attempt < self.MAX_RETRIES:
                    await asyncio.sleep(0.2 * (2 ** (attempt - 1)))

        return ActionResult(
            success=False,
            action=incident.diagnosis.strategy,
            attempts=self.MAX_RETRIES,
            status_code=last_status,
            error=last_error or "Retry budget exhausted",
        )

    def _repair_json(self, incident: IncidentRecord) -> ActionResult:
        body = incident.request.response_body
        start, end = body.find("{"), body.rfind("}")
        if start < 0 or end <= start:
            return ActionResult(
                success=False,
                action="extract_and_validate_json",
                error="No JSON object found",
            )
        try:
            output = json.loads(body[start : end + 1])
        except json.JSONDecodeError as exc:
            return ActionResult(success=False, action="extract_and_validate_json", error=str(exc))
        return ActionResult(success=True, action="extract_and_validate_json", output=output)

    def _repair_schema(self, incident: IncidentRecord) -> ActionResult:
        try:
            output = json.loads(incident.request.response_body)
        except json.JSONDecodeError as exc:
            return ActionResult(success=False, action="nullable_schema_repair", error=str(exc))
        if not isinstance(output, dict):
            return ActionResult(
                success=False,
                action="nullable_schema_repair",
                error="Response is not an object",
            )
        for field in incident.request.expected_schema:
            output.setdefault(field, None)
        return ActionResult(success=True, action="nullable_schema_repair", output=output)

    def _fallback(self, incident: IncidentRecord) -> ActionResult:
        output = {
            "answer": "The service is temporarily unavailable. Please retry shortly.",
            "confidence": 0,
            "degraded": True,
            "incidentId": incident.id,
        }
        return ActionResult(success=True, action="controlled_fallback", output=output)


def verify(incident: IncidentRecord) -> tuple[bool, str]:
    result = incident.action_result
    if result is None or not result.success:
        return False, "The recovery action did not complete successfully."
    if result.status_code is not None and not 200 <= result.status_code < 300:
        return False, f"The target still returns HTTP {result.status_code}."
    if incident.request.expected_schema and isinstance(result.output, dict):
        missing = [
            field for field in incident.request.expected_schema if field not in result.output
        ]
        if missing:
            return False, f"Verification failed; missing fields: {', '.join(missing)}."
    return True, "Recovery output passed the configured verification checks."
