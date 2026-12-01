"""Persistence-only execution logger; it never invokes an LLM."""

import json
import sqlite3
import uuid
from datetime import datetime
from pathlib import Path
from typing import Any


class LoggingAgent:
    def record(self, db_path: Path, session_id: str, event_type: str, payload: dict[str, Any]) -> None:
        with sqlite3.connect(db_path) as connection:
            order = connection.execute(
                "SELECT COALESCE(MAX(event_order), 0) + 1 FROM execution_logs WHERE session_id=?",
                (session_id,),
            ).fetchone()[0]
            connection.execute(
                "INSERT INTO execution_logs(id, session_id, event_order, event_type, payload, created_at) "
                "VALUES (?, ?, ?, ?, ?, ?)",
                (
                    str(uuid.uuid4()),
                    session_id,
                    order,
                    event_type,
                    json.dumps(payload, ensure_ascii=False),
                    datetime.now().isoformat(),
                ),
            )
