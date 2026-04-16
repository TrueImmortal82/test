import sqlite3
from datetime import datetime
from contextlib import contextmanager
from pathlib import Path
from typing import Optional

from .models import Session, Step, Patch, Run


class Database:
    def __init__(self, db_path: str = "session_memory.db"):
        self.db_path = db_path
        self._init_db()

    @contextmanager
    def _conn(self):
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        try:
            yield conn
        finally:
            conn.close()

    def _init_db(self):
        with self._conn() as conn:
            conn.executescript("""
                CREATE TABLE IF NOT EXISTS sessions (
                    id TEXT PRIMARY KEY,
                    title TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    updated_at TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'active',
                    metadata TEXT
                );

                CREATE TABLE IF NOT EXISTS steps (
                    id TEXT PRIMARY KEY,
                    session_id TEXT NOT NULL,
                    step_number INTEGER NOT NULL,
                    action TEXT NOT NULL,
                    result TEXT,
                    created_at TEXT NOT NULL,
                    metadata TEXT,
                    FOREIGN KEY (session_id) REFERENCES sessions(id)
                );

                CREATE TABLE IF NOT EXISTS patches (
                    id TEXT PRIMARY KEY,
                    session_id TEXT NOT NULL,
                    step_id TEXT,
                    file_path TEXT NOT NULL,
                    diff TEXT NOT NULL,
                    applied INTEGER NOT NULL DEFAULT 0,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (session_id) REFERENCES sessions(id),
                    FOREIGN KEY (step_id) REFERENCES steps(id)
                );

                CREATE TABLE IF NOT EXISTS runs (
                    id TEXT PRIMARY KEY,
                    session_id TEXT NOT NULL,
                    command TEXT NOT NULL,
                    exit_code INTEGER,
                    output TEXT,
                    error TEXT,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (session_id) REFERENCES sessions(id)
                );
            """)
            conn.commit()

    def create_session(self, session: Session) -> None:
        with self._conn() as conn:
            conn.execute(
                """INSERT INTO sessions (id, title, created_at, updated_at, status, metadata)
                   VALUES (?, ?, ?, ?, ?, ?)""",
                (session.id, session.title, session.created_at.isoformat(),
                 session.updated_at.isoformat(), session.status,
                 session.metadata),
            )
            conn.commit()

    def get_session(self, session_id: str) -> Optional[Session]:
        with self._conn() as conn:
            row = conn.execute("SELECT * FROM sessions WHERE id = ?", (session_id,)).fetchone()
            if row:
                return Session(id=row["id"], title=row["title"],
                           created_at=datetime.fromisoformat(row["created_at"]),
                           updated_at=datetime.fromisoformat(row["updated_at"]),
                           status=row["status"],
                           metadata=row["metadata"])
            return None

    def list_sessions(self) -> list[Session]:
        with self._conn() as conn:
            rows = conn.execute("SELECT * FROM sessions ORDER BY created_at DESC").fetchall()
            return [Session(id=row["id"], title=row["title"],
                          created_at=datetime.fromisoformat(row["created_at"]),
                          updated_at=datetime.fromisoformat(row["updated_at"]),
                          status=row["status"],
                          metadata=row["metadata"]) for row in rows]

    def create_step(self, step: Step) -> None:
        with self._conn() as conn:
            conn.execute(
                """INSERT INTO steps (id, session_id, step_number, action, result, created_at, metadata)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (step.id, step.session_id, step.step_number, step.action,
                 step.result, step.created_at.isoformat(), step.metadata),
            )
            conn.commit()

    def get_steps(self, session_id: str) -> list[Step]:
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT * FROM steps WHERE session_id = ? ORDER BY step_number",
                (session_id,)).fetchall()
            return [Step(id=row["id"], session_id=row["session_id"],
                       step_number=row["step_number"], action=row["action"],
                       result=row["result"],
                       created_at=datetime.fromisoformat(row["created_at"]),
                       metadata=row["metadata"]) for row in rows]

    def create_patch(self, patch: Patch) -> None:
        with self._conn() as conn:
            conn.execute(
                """INSERT INTO patches (id, session_id, step_id, file_path, diff, applied, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (patch.id, patch.session_id, patch.step_id, patch.file_path,
                 patch.diff, int(patch.applied), patch.created_at.isoformat()),
            )
            conn.commit()

    def get_patches(self, session_id: str) -> list[Patch]:
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT * FROM patches WHERE session_id = ? ORDER BY created_at",
                (session_id,)).fetchall()
            return [Patch(id=row["id"], session_id=row["session_id"],
                        step_id=row["step_id"], file_path=row["file_path"],
                        diff=row["diff"], applied=bool(row["applied"]),
                        created_at=datetime.fromisoformat(row["created_at"]))
                    for row in rows]

    def apply_patch(self, patch_id: str) -> None:
        with self._conn() as conn:
            conn.execute("UPDATE patches SET applied = 1 WHERE id = ?", (patch_id,))
            conn.commit()

    def create_run(self, run: Run) -> None:
        with self._conn() as conn:
            conn.execute(
                """INSERT INTO runs (id, session_id, command, exit_code, output, error, created_at)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                (run.id, run.session_id, run.command, run.exit_code, run.output,
                 run.error, run.created_at.isoformat()),
            )
            conn.commit()

    def get_runs(self, session_id: str) -> list[Run]:
        with self._conn() as conn:
            rows = conn.execute(
                "SELECT * FROM runs WHERE session_id = ? ORDER BY created_at",
                (session_id,)).fetchall()
            return [Run(id=row["id"], session_id=row["session_id"],
                      command=row["command"], exit_code=row["exit_code"],
                      output=row["output"], error=row["error"],
                      created_at=datetime.fromisoformat(row["created_at"]))
                    for row in rows]