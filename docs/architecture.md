# Architecture

```text
GoHighLevel Webhook
    -> FastAPI Backend
        -> Compliance Check (DND/DNC)
        -> Create Call Session
        -> Twilio Outbound Call
            -> Voice Prompt / Gather or Media Stream
            -> STT + LLM + TTS
            -> Structured Qualification JSON
        -> Update GHL
            -> Notes
            -> Lead Stage
            -> Appointment
```

## Safety Notes

- The assistant is limited to lead intake and scheduling.
- No diagnosis or treatment advice is allowed.
- Red flags trigger urgent human follow-up.
- PHI is minimized to operational booking data only.
