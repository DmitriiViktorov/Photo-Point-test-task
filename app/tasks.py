from .celery_app import celery
from .db import SessionLocal
from .services.dispatcher import dispatch_notification
from loguru import logger

@celery.task(
    name="app.tasks.process_notification",
    bind=True,
    autoretry_for=(Exception,),
    retry_backoff=True,
    retry_kwargs={"max_retries": 5})
def process_notification(
        self,
        notification_id: int,
        user_id: str,
        message: str,
        channels: list[str],
        recipient: dict
):
    """Celery-обработчик: открывает сессию и вызывает диспетчер."""
    import asyncio

    async def _run():
        async with SessionLocal() as session:
            await dispatch_notification(
                session,
                notification_id=notification_id,
                user_id=user_id,
                message=message,
                channels=channels,
                recipient=recipient
            )
    try:
        asyncio.run(_run())
    except Exception as e:
        logger.exception(f"Task failed: {e}")
        raise