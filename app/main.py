from fastapi import FastAPI, BackgroundTasks
from fastapi.responses import JSONResponse
from .db import init_db, SessionLocal
from .models import Notification
from .schemas import NotifyRequest, NotifyResponse
from .tasks import process_notification

app = FastAPI(title="Notification Service")
@app.on_event("startup")
async def on_startup():
    await init_db()

@app.post("/notify", response_model=NotifyResponse)
async def notify(payload: NotifyRequest):
    async with SessionLocal() as session:
        notification = Notification(user_id=payload.user_id, message=payload.message)
        session.add(notification)
        await session.commit()
        await session.refresh(notification)

    process_notification.delay(
        notification_id=notification.id,
        user_id=payload.user_id,
        message=payload.message,
        channels=payload.channels,
        recipient=payload.recipient.model_dump(),
    )

    return NotifyResponse(notification_id=notification.id, status="queued")
