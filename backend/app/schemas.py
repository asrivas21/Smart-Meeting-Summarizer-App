"""
Pydantic schemas for request/response validation.
"""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field


# User Schemas
class UserBase(BaseModel):
    email: str
    name: Optional[str] = None


class UserCreate(UserBase):
    pass


class UserResponse(UserBase):
    id: int
    created_at: datetime

    class Config:
        from_attributes = True


# Meeting Schemas
class MeetingCreate(BaseModel):
    title: str
    participants: Optional[str] = None


class MeetingResponse(BaseModel):
    id: int
    user_id: int
    title: str
    created_at: datetime
    duration_seconds: Optional[int] = None
    status: str
    participants: Optional[str] = None

    class Config:
        from_attributes = True


class MeetingDetailResponse(MeetingResponse):
    summary: Optional[dict] = None
    decisions: Optional[List[str]] = None
    tasks: List["TaskResponse"] = []


# Task Schemas
class TaskBase(BaseModel):
    text: str
    owner: Optional[str] = None
    due_date: Optional[datetime] = None
    status: str = "open"
    confidence: float = Field(ge=0.0, le=1.0)


class TaskCreate(TaskBase):
    meeting_id: int


class TaskUpdate(BaseModel):
    text: Optional[str] = None
    owner: Optional[str] = None
    due_date: Optional[datetime] = None
    status: Optional[str] = None


class TaskResponse(TaskBase):
    id: int
    meeting_id: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Summary Schemas
class SummaryResponse(BaseModel):
    summary: List[str]
    decisions: List[str]


# Export Schemas
class EmailExportResponse(BaseModel):
    subject: str
    body: str


# Update forward references
MeetingDetailResponse.model_rebuild()
TaskResponse.model_rebuild()

