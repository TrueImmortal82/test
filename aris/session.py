"""Session management for Aris."""

from __future__ import annotations

import json
from dataclasses import dataclass, field, asdict
from datetime import datetime
from pathlib import Path
from typing import Any


@dataclass
class Message:
    """Chat message."""
    role: str
    content: str
    timestamp: str = field(default_factory=lambda: datetime.now().isoformat())


@dataclass
class Session:
    """Chat session."""
    id: str
    name: str
    created_at: str
    messages: list[Message] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        """Convert to dict."""
        return {
            "id": self.id,
            "name": self.name,
            "created_at": self.created_at,
            "messages": [asdict(m) for m in self.messages],
        }

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> Session:
        """Create from dict."""
        return cls(
            id=data["id"],
            name=data["name"],
            created_at=data["created_at"],
            messages=[Message(**m) for m in data.get("messages", [])],
        )


class SessionManager:
    """Manages chat sessions."""

    def __init__(self, session_dir: Path):
        """Initialize session manager.
        
        Args:
            session_dir: Directory to store sessions.
        """
        self._session_dir = session_dir
        self._session_dir.mkdir(parents=True, exist_ok=True)

    def create_session(self, name: str | None = None) -> Session:
        """Create a new session."""
        session_id = f"session_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
        name = name or f"Session {datetime.now().strftime('%Y-%m-%d %H:%M')}"
        
        session = Session(
            id=session_id,
            name=name,
            created_at=datetime.now().isoformat(),
        )
        self._save_session(session)
        return session

    def get_session(self, session_id: str) -> Session | None:
        """Get session by ID."""
        session_path = self._session_dir / f"{session_id}.json"
        if not session_path.exists():
            return None
        
        with open(session_path) as f:
            return Session.from_dict(json.load(f))

    def list_sessions(self) -> list[Session]:
        """List all sessions."""
        sessions = []
        for session_path in self._session_dir.glob("*.json"):
            with open(session_path) as f:
                sessions.append(Session.from_dict(json.load(f)))
        
        return sorted(sessions, key=lambda s: s.created_at, reverse=True)

    def update_session(self, session: Session) -> None:
        """Update and save session."""
        self._save_session(session)

    def delete_session(self, session_id: str) -> bool:
        """Delete a session."""
        session_path = self._session_dir / f"{session_id}.json"
        if session_path.exists():
            session_path.unlink()
            return True
        return False

    def _save_session(self, session: Session) -> None:
        """Save session to disk."""
        session_path = self._session_dir / f"{session.id}.json"
        with open(session_path, "w") as f:
            json.dump(session.to_dict(), f, indent=2)