import uuid
import logging
from datetime import datetime
from pathlib import Path
from typing import Optional

from .models import Session, Step, Patch, Run
from .database import Database


class SessionManager:
    def __init__(self, db_path: str = "session_memory.db"):
        self.db = Database(db_path)
        self.logger = logging.getLogger(__name__)

    def create_session(self, title: str, metadata: Optional[dict] = None) -> Session:
        session = Session(
            id=str(uuid.uuid4()),
            title=title,
            metadata=metadata,
        )
        self.db.create_session(session)
        self.logger.info(f"Created session: {session.id} - {title}")
        return session

    def get_session(self, session_id: str) -> Optional[Session]:
        return self.db.get_session(session_id)

    def list_sessions(self) -> list[Session]:
        return self.db.list_sessions()

    def log_step(self, session_id: str, action: str, result: Optional[str] = None,
                metadata: Optional[dict] = None) -> Step:
        steps = self.db.get_steps(session_id)
        step_number = len(steps) + 1

        step = Step(
            id=str(uuid.uuid4()),
            session_id=session_id,
            step_number=step_number,
            action=action,
            result=result,
            metadata=metadata,
        )
        self.db.create_step(step)
        self.logger.info(f"Logged step {step_number} for session {session_id}: {action}")
        return step

    def log_patch(self, session_id: str, file_path: str, diff: str,
                step_id: Optional[str] = None) -> Patch:
        patch = Patch(
            id=str(uuid.uuid4()),
            session_id=session_id,
            step_id=step_id,
            file_path=file_path,
            diff=diff,
        )
        self.db.create_patch(patch)
        self.logger.info(f"Logged patch for session {session_id}: {file_path}")
        return patch

    def mark_patch_applied(self, patch_id: str) -> None:
        self.db.apply_patch(patch_id)
        self.logger.info(f"Marked patch as applied: {patch_id}")

    def log_run(self, session_id: str, command: str, exit_code: Optional[int] = None,
              output: Optional[str] = None, error: Optional[str] = None) -> Run:
        run = Run(
            id=str(uuid.uuid4()),
            session_id=session_id,
            command=command,
            exit_code=exit_code,
            output=output,
            error=error,
        )
        self.db.create_run(run)
        self.logger.info(f"Logged run for session {session_id}: {command} (exit={exit_code})")
        return run

    def get_session_history(self, session_id: str) -> dict:
        session = self.db.get_session(session_id)
        if not session:
            return {}

        steps = self.db.get_steps(session_id)
        patches = self.db.get_patches(session_id)
        runs = self.db.get_runs(session_id)

        return {
            "session": session,
            "steps": steps,
            "patches": patches,
            "runs": runs,
        }