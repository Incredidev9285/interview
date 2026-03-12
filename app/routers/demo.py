from fastapi import APIRouter

from app.schemas import QualificationRequest
from app.services.ai_service import process_transcript_and_extract
from app.services.compliance import evaluate_red_flags

router = APIRouter(tags=['demo'])


@router.post('/qualify')
async def qualify_transcript(payload: QualificationRequest):
    extracted = await process_transcript_and_extract(payload.contact_id, payload.transcript)
    escalate, reason = evaluate_red_flags(extracted)
    extracted['needs_human_escalation'] = escalate
    extracted['escalation_reason'] = reason
    return extracted
