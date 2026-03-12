from __future__ import annotations

from typing import Any


RED_FLAG_REASONS = {
    'severe_pain': 'Pain level is 8 to 10.',
    'swelling_with_fever': 'Swelling and fever may indicate urgent infection risk.',
    'dental_trauma': 'Recent trauma requires quick human review.',
    'allergy_flag': 'Possible allergy concern needs human follow-up.',
}


def can_call_contact(contact: dict[str, Any]) -> tuple[bool, str | None]:
    phone = contact.get('phone')
    dnd = contact.get('dnd', False)

    if not phone:
        return False, 'missing_phone'
    if dnd:
        return False, 'dnd_enabled'

    # Extend here with quiet-hours, consent windows, and internal DNC lists.
    return True, None


def parse_pain_score(value: str | None) -> int | None:
    if not value:
        return None
    digits = ''.join(ch for ch in value if ch.isdigit())
    if not digits:
        return None
    if len(digits) >= 2 and digits[:2] == '10':
        return 10
    return int(digits[0])


def evaluate_red_flags(data: dict[str, Any]) -> tuple[bool, str | None]:
    pain_score = parse_pain_score(data.get('pain_level'))
    swelling = bool(data.get('swelling'))
    fever = bool(data.get('fever'))
    trauma = bool(data.get('trauma'))
    allergy_flag = bool(data.get('allergy_flag'))

    if pain_score is not None and pain_score >= 8:
        return True, 'severe_pain'
    if swelling and fever:
        return True, 'swelling_with_fever'
    if trauma:
        return True, 'dental_trauma'
    if allergy_flag:
        return True, 'allergy_flag'
    return False, None
