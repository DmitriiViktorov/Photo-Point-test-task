from pydantic import BaseModel, Field, EmailStr
from typing import Literal


Channel = Literal["email", "sms", "telegram"]


class Recipient(BaseModel):
    email: EmailStr | None = None
    phone: str | None = None
    telegram_chat_id: str | None = None


class NotifyRequest(BaseModel):
    user_id: str = Field(..., examples=["42"])
    message: str
    channels: list[Channel] = ["email", "sms", "telegram"]
    recipient: Recipient


class NotifyResponse(BaseModel):
    notification_id: int
    status: str