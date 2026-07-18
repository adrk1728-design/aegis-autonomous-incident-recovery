from __future__ import annotations

import asyncio
import json
import os
from collections.abc import AsyncIterator
from pathlib import Path

from fastapi import FastAPI, Header, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse

from .domain import IncidentRecord, IncidentRequest
from .engine import IncidentEngine
from .store import IncidentStore


def create_app(db_path: str | Path | None = None) -> FastAPI:
    app = FastAPI(title="Aegis Control Plane", version="0.1.0")
    resolved_db = db_path or os.getenv("AEGIS_DB_PATH", "aegis.db")
    app.state.engine = IncidentEngine(IncidentStore(resolved_db))

    app.add_middleware(
        CORSMiddleware,
        allow_origins=os.getenv("AEGIS_ALLOWED_ORIGINS", "http://localhost:3000").split(","),
        allow_credentials=False,
        allow_methods=["GET", "POST"],
        allow_headers=["Content-Type", "Idempotency-Key"],
    )

    @app.get("/health")
    async def health() -> dict[str, str]:
        return {"status": "healthy", "service": "aegis-control-plane"}

    @app.post("/v1/incidents", response_model=IncidentRecord, status_code=202)
    async def create_incident(
        payload: IncidentRequest,
        idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
    ) -> IncidentRecord:
        return await app.state.engine.create(payload, idempotency_key)

    @app.get("/v1/incidents/{incident_id}", response_model=IncidentRecord)
    async def get_incident(incident_id: str) -> IncidentRecord:
        incident = app.state.engine.store.get(incident_id)
        if incident is None:
            raise HTTPException(status_code=404, detail="Incident not found")
        return incident

    @app.post("/v1/incidents/{incident_id}/approve", response_model=IncidentRecord)
    async def approve_incident(incident_id: str) -> IncidentRecord:
        incident = await app.state.engine.approve(incident_id)
        if incident is None:
            raise HTTPException(status_code=404, detail="Incident not found")
        return incident

    @app.get("/v1/incidents/{incident_id}/events")
    async def stream_events(incident_id: str) -> StreamingResponse:
        if app.state.engine.store.get(incident_id) is None:
            raise HTTPException(status_code=404, detail="Incident not found")

        async def event_source() -> AsyncIterator[str]:
            sent = 0
            terminal = {"recovered", "escalated", "failed"}
            for _ in range(120):
                incident = app.state.engine.store.get(incident_id)
                if incident is None:
                    return
                while sent < len(incident.timeline):
                    event = incident.timeline[sent].model_dump(mode="json")
                    sent += 1
                    yield f"event: incident\ndata: {json.dumps(event)}\n\n"
                if incident.state.value in terminal:
                    return
                await asyncio.sleep(0.5)

        return StreamingResponse(event_source(), media_type="text/event-stream")

    return app


app = create_app()
