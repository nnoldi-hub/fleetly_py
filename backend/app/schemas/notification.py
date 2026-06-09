import uuid

from pydantic import BaseModel

from app.models.notification import NotificationType


class NotificationResponse(BaseModel):
    id: uuid.UUID
    notif_type: NotificationType
    title: str
    message: str
    is_read: bool
    document_id: uuid.UUID | None
    driver_id: uuid.UUID | None

    model_config = {"from_attributes": True}


class NotificationListResponse(BaseModel):
    items: list[NotificationResponse]
    total: int
    unread_count: int
