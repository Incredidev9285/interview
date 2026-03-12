from __future__ import annotations

import logging
from typing import Any

import httpx

from app.config import settings

logger = logging.getLogger(__name__)

HEADERS = {
    'Authorization': f'Bearer {settings.ghl_api_key}',
    'Version': '2021-07-28',
    'Content-Type': 'application/json',
    'Accept': 'application/json',
}


async def _request(method: str, path: str, payload: dict[str, Any]) -> dict[str, Any]:
    if not settings.enable_real_ghl:
        logger.info('Mock GHL %s %s payload=%s', method, path, payload)
        return {'mocked': True, 'method': method, 'path': path, 'payload': payload}

    async with httpx.AsyncClient(timeout=20.0) as client:
        response = await client.request(
            method,
            f'{settings.ghl_base_url}{path}',
            headers=HEADERS,
            json=payload,
        )
        response.raise_for_status()
        return response.json()


async def add_contact_note(contact_id: str, body: str) -> dict[str, Any]:
    return await _request('POST', f'/contacts/{contact_id}/notes', {'body': body})


async def update_contact_stage(contact_id: str, stage: str) -> dict[str, Any]:
    payload = {
        'customFields': [
            {'key': 'lead_stage', 'field_value': stage},
        ]
    }
    return await _request('PUT', f'/contacts/{contact_id}', payload)


async def create_appointment(contact_id: str, start_time: str, notes: str | None = None) -> dict[str, Any]:
    payload = {
        'locationId': settings.ghl_location_id,
        'contactId': contact_id,
        'startTime': start_time,
        'title': 'Dental Consultation Request',
        'appointmentStatus': 'confirmed',
        'notes': notes or '',
    }
    return await _request('POST', '/appointments/', payload)
