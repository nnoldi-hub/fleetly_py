import uuid

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.notification import Notification
from app.schemas.notification import NotificationListResponse, NotificationResponse


class NotificationService:
    def __init__(self, db: AsyncSession, company_id: uuid.UUID) -> None:
        self.db = db
        self.company_id = company_id

    async def list_notifications(
        self, page: int = 1, page_size: int = 30, unread_only: bool = False
    ) -> NotificationListResponse:
        q = select(Notification).where(Notification.company_id == self.company_id)
        if unread_only:
            q = q.where(Notification.is_read == False)  # noqa: E712

        count_q = select(func.count()).select_from(q.subquery())
        total = (await self.db.execute(count_q)).scalar_one()

        unread_q = select(func.count()).where(
            Notification.company_id == self.company_id,
            Notification.is_read == False,  # noqa: E712
        )
        unread_count = (await self.db.execute(unread_q)).scalar_one()

        offset = (page - 1) * page_size
        q = q.order_by(Notification.created_at.desc()).offset(offset).limit(page_size)
        items = (await self.db.execute(q)).scalars().all()

        return NotificationListResponse(
            items=[NotificationResponse.model_validate(n) for n in items],
            total=total,
            unread_count=unread_count,
        )

    async def mark_read(self, notif_id: uuid.UUID) -> None:
        result = await self.db.execute(
            select(Notification).where(
                Notification.id == notif_id,
                Notification.company_id == self.company_id,
            )
        )
        notif = result.scalar_one_or_none()
        if notif:
            notif.is_read = True
            await self.db.flush()

    async def mark_all_read(self) -> int:
        result = await self.db.execute(
            select(Notification).where(
                Notification.company_id == self.company_id,
                Notification.is_read == False,  # noqa: E712
            )
        )
        notifications = result.scalars().all()
        for n in notifications:
            n.is_read = True
        await self.db.flush()
        return len(notifications)
