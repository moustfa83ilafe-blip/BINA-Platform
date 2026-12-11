from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class NotificationResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    organization_id: UUID
    user_id: UUID
    title_ar: str | None = None
    title_en: str | None = None
    title_fr: str | None = None
    message: str | None = None
    message_en: str | None = None
    message_fr: str | None = None
    notification_type: str | None = None
    is_read: bool
    created_at: datetime


class UnreadCountResponse(BaseModel):
    unread_count: int
