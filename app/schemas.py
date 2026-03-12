from typing import Optional
from pydantic import BaseModel, Field


class GHLContact(BaseModel):
    id: str
    firstName: Optional[str] = None
    phone: Optional[str] = None
    email: Optional[str] = None
    dnd: bool = False


class GHLWebhookPayload(BaseModel):
    event: str
    contact: GHLContact


class QualificationResult(BaseModel):
    contact_id: str
    call_status: str = 'completed'
    qualified: bool = True
    chief_complaint: Optional[str] = None
    pain_level: Optional[str] = None
    swelling: Optional[bool] = None
    fever: Optional[bool] = None
    trauma: Optional[bool] = None
    allergy_flag: Optional[bool] = None
    insurance: Optional[str] = None
    preferred_slot: Optional[str] = None
    needs_human_escalation: bool = False
    escalation_reason: Optional[str] = None
    summary: Optional[str] = None


class QualificationRequest(BaseModel):
    transcript: str = Field(..., min_length=3)
    contact_id: str


class CallSessionCreate(BaseModel):
    contact_id: str
    phone: str
    status: str = 'queued'


class CallSessionRead(BaseModel):
    id: int
    contact_id: str
    call_sid: Optional[str] = None
    phone: str
    status: str
    qualification_summary: Optional[str] = None
    transcript: Optional[str] = None
    preferred_slot: Optional[str] = None
    escalation_reason: Optional[str] = None
    needs_human_escalation: bool

    class Config:
        from_attributes = True
