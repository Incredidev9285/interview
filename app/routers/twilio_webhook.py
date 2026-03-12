from fastapi import APIRouter, Depends, Request
from fastapi.responses import Response
from sqlalchemy.orm import Session
from twilio.twiml.voice_response import Gather, VoiceResponse

from app.db.base import get_db
from app.services.ai_service import process_transcript_and_extract
from app.services.compliance import RED_FLAG_REASONS, evaluate_red_flags
from app.services.ghl import add_contact_note, create_appointment, update_contact_stage
from app.services.repository import get_call_session_by_contact, update_call_session

router = APIRouter(tags=['twilio'])


@router.post('/voice')
async def twilio_voice(request: Request, db: Session = Depends(get_db)):
    contact_id = request.query_params.get('contact_id', '')
    form = await request.form()
    speech_result = form.get('SpeechResult')
    vr = VoiceResponse()

    if not speech_result:
        gather = Gather(
            input='speech',
            action=f'/twilio/voice?contact_id={contact_id}',
            method='POST',
            speech_timeout='auto',
        )
        gather.say(
            "Hello, this is Nova Dental's virtual scheduling assistant. "
            'Please briefly tell me what dental issue you are experiencing, your pain level from one to ten, '
            'whether you have swelling or fever, your insurance provider if any, and your preferred appointment time.'
        )
        vr.append(gather)
        vr.say('Sorry, I did not hear anything. Goodbye.')
        return Response(content=str(vr), media_type='application/xml')

    extracted = await process_transcript_and_extract(contact_id, speech_result)
    escalate, reason = evaluate_red_flags(extracted)

    record = get_call_session_by_contact(db, contact_id)

    if escalate:
        extracted['needs_human_escalation'] = True
        extracted['escalation_reason'] = reason
        await add_contact_note(contact_id, f'URGENT AI escalation: {extracted}')
        await update_contact_stage(contact_id, 'Urgent - Human Follow Up')
        if record:
            update_call_session(
                db,
                record,
                status='urgent',
                transcript=speech_result,
                qualification_summary=extracted.get('summary'),
                preferred_slot=extracted.get('preferred_slot'),
                escalation_reason=reason,
                needs_human_escalation=True,
            )
        vr.say(
            "Thank you. Based on what you shared, I am escalating this to our team right away. "
            'I cannot provide clinical advice, but a human staff member will follow up as soon as possible.'
        )
        vr.hangup()
        return Response(content=str(vr), media_type='application/xml')

    await add_contact_note(contact_id, f'AI qualification completed: {extracted}')
    await update_contact_stage(contact_id, 'Qualified Lead')
    if extracted.get('preferred_slot'):
        await create_appointment(contact_id, extracted['preferred_slot'], extracted.get('summary'))

    if record:
        update_call_session(
            db,
            record,
            status='completed',
            transcript=speech_result,
            qualification_summary=extracted.get('summary'),
            preferred_slot=extracted.get('preferred_slot'),
            needs_human_escalation=False,
        )

    vr.say('Thank you. I have recorded your information and our team will confirm the appointment details shortly. Goodbye.')
    vr.hangup()
    return Response(content=str(vr), media_type='application/xml')


@router.post('/status')
async def twilio_status(request: Request, db: Session = Depends(get_db)):
    contact_id = request.query_params.get('contact_id', '')
    form = await request.form()
    record = get_call_session_by_contact(db, contact_id)
    if record and form.get('CallStatus'):
        update_call_session(db, record, status=form.get('CallStatus'))
    return {'ok': True, 'event': dict(form)}


@router.get('/red-flags')
async def red_flags_reference():
    return RED_FLAG_REASONS
