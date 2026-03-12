from fastapi import FastAPI

from app.db.base import Base, engine
from app.logging import configure_logging
from app.routers import demo, ghl_webhook, twilio_webhook

configure_logging()
Base.metadata.create_all(bind=engine)

app = FastAPI(title='Dental AI Voice Assistant', version='1.0.0')

app.include_router(ghl_webhook.router, prefix='/webhooks')
app.include_router(twilio_webhook.router, prefix='/twilio')
app.include_router(demo.router, prefix='/demo')


@app.get('/health')
async def health():
    return {'status': 'ok'}
