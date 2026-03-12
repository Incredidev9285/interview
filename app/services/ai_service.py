from __future__ import annotations

import json
import re
from typing import Any

from openai import OpenAI

from app.config import settings

SYSTEM_PROMPT = """
You are a dental office virtual scheduling assistant.
Your job is only to qualify the lead for scheduling and urgency routing.

Rules:
- Do not provide diagnosis, treatment recommendations, or medical advice.
- Collect only minimal necessary information:
  1. chief complaint
  2. pain level from 1 to 10
  3. swelling (true/false)
  4. fever (true/false)
  5. trauma (true/false)
  6. allergy_flag (true/false if patient mentions allergy concern)
  7. insurance provider
  8. preferred appointment slot
- If the caller describes severe pain 8 to 10, swelling with fever, trauma, or allergies, mark for urgent human escalation.
- Output valid JSON only. No markdown. No explanation.
- If a field is unknown, set it to null.
""".strip()


def _mock_extract(transcript: str) -> dict[str, Any]:
    lowered = transcript.lower()

    pain_match = re.search(r'(?:pain(?: level)?(?: is|\s)?|about|around)\s*(10|[1-9])', lowered)
    pain_level = f"{pain_match.group(1)}/10" if pain_match else None

    no_swelling = any(phrase in lowered for phrase in ['no swelling', 'without swelling'])
    no_fever = any(phrase in lowered for phrase in ['no fever', 'without fever', 'no swelling or fever', 'no fever or swelling'])
    swelling = 'swelling' in lowered and not no_swelling and 'swelling + fever' in lowered
    if 'swelling' in lowered and not no_swelling and 'no swelling or fever' not in lowered and 'no fever or swelling' not in lowered:
        swelling = True
    fever = 'fever' in lowered and not no_fever
    trauma = any(term in lowered for term in ['trauma', 'hit tooth', 'broken tooth', 'cracked tooth', 'fell'])
    allergy_flag = 'allerg' in lowered

    insurance = None
    for provider in ['sun life', 'manulife', 'blue cross', 'aetna', 'cigna']:
        if provider in lowered:
            insurance = provider.title()
            break

    preferred_slot = None
    if 'tomorrow' in lowered and '3' in lowered:
        preferred_slot = '2026-03-13 15:30'
    elif 'monday morning' in lowered:
        preferred_slot = '2026-03-16 09:00'

    complaint = transcript.split('.')[0][:160] if transcript else None

    return {
        'qualified': True,
        'chief_complaint': complaint,
        'pain_level': pain_level,
        'swelling': swelling,
        'fever': fever,
        'trauma': trauma,
        'allergy_flag': allergy_flag,
        'insurance': insurance,
        'preferred_slot': preferred_slot,
        'needs_human_escalation': False,
        'escalation_reason': None,
        'summary': f'Caller said: {complaint}' if complaint else 'Qualification complete.',
    }


async def process_transcript_and_extract(contact_id: str, transcript: str) -> dict[str, Any]:
    if not settings.enable_real_llm:
        data = _mock_extract(transcript)
        data['contact_id'] = contact_id
        data['call_status'] = 'completed'
        return data

    client = OpenAI(api_key=settings.openai_api_key)
    user_prompt = f'Extract the structured intake information from this caller transcript:\n\nTranscript:\n"""{transcript}"""'

    response = client.chat.completions.create(
        model=settings.openai_model,
        temperature=0,
        messages=[
            {'role': 'system', 'content': SYSTEM_PROMPT},
            {'role': 'user', 'content': user_prompt},
        ],
        response_format={'type': 'json_object'},
    )

    content = response.choices[0].message.content
    data = json.loads(content)
    data['contact_id'] = contact_id
    data['call_status'] = 'completed'
    return data
