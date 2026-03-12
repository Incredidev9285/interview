from __future__ import annotations

import logging
from twilio.rest import Client

from app.config import settings

logger = logging.getLogger(__name__)


async def initiate_outbound_call(to_number: str, contact_id: str, greeting: str) -> str:
    if not settings.enable_real_twilio:
        call_sid = f'MOCK_CALL_{contact_id}'
        logger.info('Mock Twilio call created to=%s contact_id=%s', to_number, contact_id)
        return call_sid

    client = Client(settings.twilio_account_sid, settings.twilio_auth_token)
    status_callback = f'{settings.app_base_url}/twilio/status?contact_id={contact_id}'
    voice_url = f'{settings.app_base_url}/twilio/voice?contact_id={contact_id}'

    call = client.calls.create(
        to=to_number,
        from_=settings.twilio_number,
        url=voice_url,
        method='POST',
        status_callback=status_callback,
        status_callback_method='POST',
        status_callback_event=['initiated', 'ringing', 'answered', 'completed'],
    )
    logger.info('Twilio call initiated sid=%s contact_id=%s greeting=%s', call.sid, contact_id, greeting)
    return call.sid
