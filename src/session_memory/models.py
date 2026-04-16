from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field


class Session(BaseModel):
    id: str
    title: str
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    status: str = "active"
    metadata: Optional[dict] = None


class Step(BaseModel):
    id: str
    session_id: str
    step_number: int
    action: str
    result: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    metadata: Optional[dict] = None


class Patch(BaseModel):
    id: str
    session_id: str
    step_id: Optional[str] = None
    file_path: str
    diff: str
    applied: bool = False
    created_at: datetime = Field(default_factory=datetime.utcnow)


class Run(BaseModel):
    id: str
    session_id: str
    command: str
    exit_code: Optional[int] = None
    output: Optional[str] = None
    error: Optional[str] = None
    created_at: datetime = Field(default_factory=datetime.utcnow)