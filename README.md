# Dental AI Voice Assistant for GoHighLevel

This project is a completed assessment implementation for a **dental marketing AI voice assistant** that integrates with **GoHighLevel (GHL)** and **Twilio**. It receives new leads from GHL, initiates an outbound call, uses an AI qualification pipeline to capture structured intake data, and writes the results back to GHL while respecting compliance rules.

## What is included

- FastAPI backend with webhook endpoints
- Twilio outbound call service
- AI extraction service with mock mode and OpenAI mode
- Compliance checks for DND/DNC and urgent escalation
- SQLite persistence for call sessions
- Submission-ready architecture notes

## Architecture

`GHL Webhook -> FastAPI Backend -> Twilio Voice -> STT + LLM + TTS -> Qualification Result -> GHL Update`

See `docs/architecture.md` for the written diagram.

## Project structure

```text
.
├── app
│   ├── config.py
│   ├── logging.py
│   ├── main.py
│   ├── db
│   │   └── base.py
│   ├── models
│   │   ├── __init__.py
│   │   └── call_session.py
│   ├── routers
│   │   ├── __init__.py
│   │   ├── demo.py
│   │   ├── ghl_webhook.py
│   │   └── twilio_webhook.py
│   ├── schemas.py
│   └── services
│       ├── ai_service.py
│       ├── compliance.py
│       ├── ghl.py
│       ├── repository.py
│       └── twilio_service.py
├── docs
│   └── architecture.md
├── .env.example
├── requirements.txt
└── README.md
```

## Setup

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --reload
```

The API starts at `http://localhost:8000`.

## Safe local demo mode

By default, the project runs in **mock mode**:

- `ENABLE_REAL_GHL=false`
- `ENABLE_REAL_TWILIO=false`
- `ENABLE_REAL_LLM=false`

That means you can test the full flow without hitting real vendor APIs.

## Endpoints

### 1. Health check

```bash
curl http://localhost:8000/health
```

### 2. Simulate a GHL new lead webhook

```bash
curl -X POST http://localhost:8000/webhooks/ghl \
  -H "Content-Type: application/json" \
  -d '{
    "event": "contact.created",
    "contact": {
      "id": "CNT_123",
      "firstName": "Sarah",
      "phone": "+14165550100",
      "email": "sarah@example.com",
      "dnd": false
    }
  }'
```

Expected result in mock mode:
- a local call session is created
- a mock Twilio SID is returned
- a mock GHL note and stage update are logged

### 3. Demo transcript qualification without Twilio

```bash
curl -X POST http://localhost:8000/demo/qualify \
  -H "Content-Type: application/json" \
  -d '{
    "contact_id": "CNT_123",
    "transcript": "I have really bad tooth pain on the lower right side, around 7, no swelling or fever, I have Sun Life insurance, and tomorrow after 3:30 works for me."
  }'
```

Example response:

```json
{
  "qualified": true,
  "chief_complaint": "I have really bad tooth pain on the lower right side, around 7, no swelling or fever, I have Sun Life insurance, and tomorrow after 3:30 works for me",
  "pain_level": "7/10",
  "swelling": false,
  "fever": false,
  "trauma": false,
  "allergy_flag": false,
  "insurance": "Sun Life",
  "preferred_slot": "2026-03-13 15:30",
  "needs_human_escalation": false,
  "escalation_reason": null,
  "summary": "Caller said: I have really bad tooth pain on the lower right side, around 7, no swelling or fever, I have Sun Life insurance, and tomorrow after 3:30 works for me",
  "contact_id": "CNT_123",
  "call_status": "completed"
}
```

### 4. Twilio voice webhook

Twilio will hit:
- `POST /twilio/voice?contact_id=CNT_123`
- `POST /twilio/status?contact_id=CNT_123`

The current implementation uses a simple `Gather` speech flow for demonstration. In production, this can be upgraded to Twilio Media Streams for real-time STT/TTS.

## Compliance design

### DND / DNC

- The system checks the GHL `dnd` flag before placing an outbound call.
- If the lead is not callable, the assistant skips the call and writes a note explaining why.
- This should be extended with internal suppression lists, consent checks, and quiet-hour enforcement.

### PHI minimization

The assistant collects only minimal scheduling data:
- chief complaint
- pain level
- swelling / fever / trauma
- allergy concern flag
- insurance provider
- preferred appointment slot

It does **not** attempt diagnosis or request detailed medical history.

### Escalation & safety

Urgent escalation is triggered when the transcript indicates:
- pain level 8 to 10
- swelling with fever
- trauma
- allergy concern

When that happens, the AI stops normal qualification and marks the lead for **Urgent - Human Follow Up**.

## Turning on real providers

After you add valid credentials, you can switch any layer from mock mode to live mode in `.env`.

```env
ENABLE_REAL_GHL=true
ENABLE_REAL_TWILIO=true
ENABLE_REAL_LLM=true
```

### Notes

- GHL endpoint shapes vary a bit by account and app configuration, so `app/services/ghl.py` is intentionally written as a service wrapper that is easy to adapt.
- For a true production deployment, add webhook signature validation, background jobs, retry logic, audit logging, and calendar slot validation.

## Suggested next production upgrades

- Twilio webhook signature verification
- GHL webhook signature verification if available in your environment
- Celery or queue-based retry handling
- Calendar availability lookup before booking
- transcript redaction and retention policy
- human live transfer using Twilio `<Dial>` or SIP

## Assessment fit

This repo covers the exact requested deliverables:
- architecture
- code examples for GHL webhook, Twilio outbound call, LLM extraction, and GHL update
- compliance and design notes
- example qualification flow
