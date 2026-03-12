from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.db.base import get_db
from app.schemas import GHLWebhookPayload
from app.services.compliance import can_call_contact
from app.services.ghl import add_contact_note, update_contact_stage
from app.services.repository import create_call_session, update_call_session
from app.services.twilio_service import initiate_outbound_call

router = APIRouter(tags=['ghl'])


@router.post('/ghl')
async def handle_ghl_webhook(payload: GHLWebhookPayload, db: Session = Depends(get_db)):
    if payload.event != 'contact.created':
        return {'ignored': True, 'reason': 'unsupported_event'}

    contact = payload.contact.model_dump()
    allowed, reason = can_call_contact(contact)

    if not allowed:
        await add_contact_note(contact['id'], f'AI voice assistant skipped outbound call. Reason: {reason}')
        await update_contact_stage(contact['id'], 'Do Not Call' if reason == 'dnd_enabled' else 'Needs Review')
        return {'ok': True, 'called': False, 'reason': reason}

    session = create_call_session(db, contact_id=contact['id'], phone=contact['phone'], status='queued')
    greeting = (
        f"Hello {contact.get('firstName') or ''}, this is Nova Dental's virtual scheduling assistant. "
        'I am calling about your recent inquiry. I can help collect a few details and assist with booking.'
    )
    call_sid = await initiate_outbound_call(contact['phone'], contact['id'], greeting)
    update_call_session(db, session, call_sid=call_sid, status='initiated')

    await add_contact_note(contact['id'], f'AI outbound qualification call initiated. Twilio SID: {call_sid}')
    await update_contact_stage(contact['id'], 'Attempted Contact')

    return {'ok': True, 'called': True, 'call_sid': call_sid, 'session_id': session.id}
