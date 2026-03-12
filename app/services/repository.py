from sqlalchemy.orm import Session
from app.models import CallSession


def create_call_session(db: Session, contact_id: str, phone: str, status: str = 'queued') -> CallSession:
    record = CallSession(contact_id=contact_id, phone=phone, status=status)
    db.add(record)
    db.commit()
    db.refresh(record)
    return record


def get_call_session_by_contact(db: Session, contact_id: str) -> CallSession | None:
    return db.query(CallSession).filter(CallSession.contact_id == contact_id).order_by(CallSession.id.desc()).first()


def update_call_session(
    db: Session,
    record: CallSession,
    *,
    call_sid: str | None = None,
    status: str | None = None,
    transcript: str | None = None,
    qualification_summary: str | None = None,
    preferred_slot: str | None = None,
    escalation_reason: str | None = None,
    needs_human_escalation: bool | None = None,
) -> CallSession:
    if call_sid is not None:
        record.call_sid = call_sid
    if status is not None:
        record.status = status
    if transcript is not None:
        record.transcript = transcript
    if qualification_summary is not None:
        record.qualification_summary = qualification_summary
    if preferred_slot is not None:
        record.preferred_slot = preferred_slot
    if escalation_reason is not None:
        record.escalation_reason = escalation_reason
    if needs_human_escalation is not None:
        record.needs_human_escalation = needs_human_escalation
    db.add(record)
    db.commit()
    db.refresh(record)
    return record
