from __future__ import annotations

import sqlite3
from pathlib import Path

from .domain import IncidentRecord


class IncidentStore:
    def __init__(self, db_path: str | Path) -> None:
        self.db_path = str(db_path)
        self._initialize()

    def _connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self.db_path)
        connection.row_factory = sqlite3.Row
        return connection

    def _initialize(self) -> None:
        with self._connect() as connection:
            connection.execute(
                """
                CREATE TABLE IF NOT EXISTS incidents (
                    id TEXT PRIMARY KEY,
                    idempotency_key TEXT UNIQUE NOT NULL,
                    payload TEXT NOT NULL,
                    updated_at TEXT NOT NULL
                )
                """
            )

    def save(self, incident: IncidentRecord) -> IncidentRecord:
        with self._connect() as connection:
            connection.execute(
                """
                INSERT INTO incidents (id, idempotency_key, payload, updated_at)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(id) DO UPDATE SET
                    payload = excluded.payload,
                    updated_at = excluded.updated_at
                """,
                (
                    incident.id,
                    incident.idempotency_key,
                    incident.model_dump_json(by_alias=True),
                    incident.updated_at.isoformat(),
                ),
            )
        return incident

    def get(self, incident_id: str) -> IncidentRecord | None:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT payload FROM incidents WHERE id = ?", (incident_id,)
            ).fetchone()
        return IncidentRecord.model_validate_json(row["payload"]) if row else None

    def get_by_idempotency_key(self, key: str) -> IncidentRecord | None:
        with self._connect() as connection:
            row = connection.execute(
                "SELECT payload FROM incidents WHERE idempotency_key = ?", (key,)
            ).fetchone()
        return IncidentRecord.model_validate_json(row["payload"]) if row else None

