from sqlalchemy import Boolean, Column, DateTime, Integer, String, Text
from sqlalchemy.sql import func
from app.db.base import Base


class CallSession(Base):
    __tablename__ = 'call_sessions'

    id = Column(Integer, primary_key=True, index=True)
    contact_id = Column(String(128), nullable=False, index=True)
    call_sid = Column(String(128), nullable=True, index=True)
    phone = Column(String(64), nullable=False)
    status = Column(String(64), nullable=False, default='queued')
    qualification_summary = Column(Text, nullable=True)
    transcript = Column(Text, nullable=True)
    preferred_slot = Column(String(64), nullable=True)
    escalation_reason = Column(String(128), nullable=True)
    needs_human_escalation = Column(Boolean, default=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(DateTime(timezone=True), server_default=func.now(), onupdate=func.now(), nullable=False)
