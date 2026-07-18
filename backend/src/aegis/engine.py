from __future__ import annotations

import hashlib

from .diagnosis import diagnose
from .domain import IncidentRecord, IncidentRequest, IncidentState, RiskLevel
from .recovery import RecoveryExecutor, verify
from .store import IncidentStore


class IncidentEngine:
    def __init__(self, store: IncidentStore, executor: RecoveryExecutor | None = None) -> None:
        self.store = store
        self.executor = executor or RecoveryExecutor()

    async def create(self, request: IncidentRequest, idempotency_key: str | None) -> IncidentRecord:
        key = idempotency_key or self._derive_key(request)
        existing = self.store.get_by_idempotency_key(key)
        if existing:
            return existing

        incident = IncidentRecord(idempotency_key=key, request=request)
        incident.add_event(IncidentState.RECEIVED, "Incident accepted and persisted.")
        self.store.save(incident)

        incident.diagnosis = diagnose(request)
        incident.add_event(
            IncidentState.DIAGNOSED,
            "Failure signals classified.",
            {"category": incident.diagnosis.category, "confidence": incident.diagnosis.confidence},
        )
        self.store.save(incident)

        if incident.diagnosis.risk is RiskLevel.BLOCKED:
            incident.add_event(
                IncidentState.ESCALATED,
                "Policy gate blocked automatic execution.",
                {"risk": incident.diagnosis.risk},
            )
            return self.store.save(incident)

        if incident.diagnosis.risk in {RiskLevel.MEDIUM, RiskLevel.HIGH}:
            incident.add_event(
                IncidentState.APPROVAL_REQUIRED,
                "Human approval is required before execution.",
                {"risk": incident.diagnosis.risk},
            )
            return self.store.save(incident)

        return await self._execute(incident)

    async def approve(self, incident_id: str) -> IncidentRecord | None:
        incident = self.store.get(incident_id)
        if incident is None:
            return None
        if incident.state is not IncidentState.APPROVAL_REQUIRED:
            return incident
        incident.add_event(IncidentState.EXECUTING, "Recovery action approved by an operator.")
        self.store.save(incident)
        return await self._execute(incident, execution_event=False)

    async def _execute(
        self, incident: IncidentRecord, *, execution_event: bool = True
    ) -> IncidentRecord:
        if execution_event:
            incident.add_event(
                IncidentState.EXECUTING,
                "Executing allowlisted recovery action.",
                {"strategy": incident.diagnosis.strategy if incident.diagnosis else None},
            )
            self.store.save(incident)

        incident.action_result = await self.executor.execute(incident)
        incident.add_event(
            IncidentState.VERIFYING,
            "Recovery action completed; running verification.",
            {"action_success": incident.action_result.success},
        )
        self.store.save(incident)

        passed, message = verify(incident)
        if passed:
            incident.add_event(IncidentState.RECOVERED, message)
        else:
            incident.add_event(IncidentState.ESCALATED, message)
        return self.store.save(incident)

    @staticmethod
    def _derive_key(request: IncidentRequest) -> str:
        content = request.model_dump_json(by_alias=True, exclude={"correlation_id"})
        return hashlib.sha256(content.encode()).hexdigest()

