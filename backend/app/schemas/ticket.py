from pydantic import BaseModel, Field
from datetime import datetime
from uuid import UUID
from typing import Optional
from ..models.ticket import TicketStatus, Priority
from .user import UserSummary


class TicketBase(BaseModel):
    title: str = Field(..., min_length=3, max_length=255)
    description: Optional[str] = Field(None, max_length=5000)
    priority: Priority = Priority.medium


class TicketCreate(TicketBase):
    assigned_to: Optional[UUID] = None


class TicketUpdate(BaseModel):
    title: Optional[str] = Field(None, min_length=3, max_length=255)
    description: Optional[str] = Field(None, max_length=5000)
    priority: Optional[Priority] = None
    assigned_to: Optional[UUID] = None


class TicketStatusUpdate(BaseModel):
    status: TicketStatus


class TicketOut(TicketBase):
    id: UUID
    status: TicketStatus
    created_by: UUID
    assigned_to: Optional[UUID] = None
    created_at: datetime
    resolved_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


class TicketDetailOut(TicketOut):
    creator: Optional[UserSummary] = None
    assigned_user: Optional[UserSummary] = None