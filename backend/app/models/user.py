from sqlalchemy import Column, String, Enum, DateTime, Boolean
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship
import uuid, enum
from datetime import datetime, timezone
from ..database import Base

class UserRole(str, enum.Enum):
    admin = "admin"
    support_agent = "support_agent"
    viewer = "viewer"

class User(Base):
    __tablename__ = "users"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4)
    email = Column(String, unique=True, nullable=False, index=True)
    username = Column(String, unique=True, nullable=False)
    hashed_password = Column(String, nullable=False)
    role = Column(Enum(UserRole), default=UserRole.viewer, nullable=False)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    assigned_tickets = relationship("Ticket", back_populates="assigned_user",
                                    foreign_keys="Ticket.assigned_to")
    created_tickets = relationship("Ticket", back_populates="creator",
                                   foreign_keys="Ticket.created_by")