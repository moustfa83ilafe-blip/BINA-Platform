from uuid import UUID

from sqlalchemy.orm import Session

from app.models import Notification, User


def notify_users(
    db: Session,
    organization_id: UUID,
    user_ids: list[UUID],
    *,
    title_ar: str,
    message: str,
    notification_type: str,
) -> int:
    """Queue tenant-local notifications in the caller's transaction."""
    recipients = {
        user.id
        for user in db.query(User.id).filter(
            User.organization_id == organization_id,
            User.id.in_(set(user_ids)),
            User.is_active.is_(True),
        ).all()
    }
    for user_id in recipients:
        db.add(Notification(
            organization_id=organization_id,
            user_id=user_id,
            title_ar=title_ar,
            message=message,
            notification_type=notification_type,
            is_read=False,
        ))
    if recipients:
        db.info["system_notification_write"] = True
    return len(recipients)


def notify_roles(
    db: Session,
    organization_id: UUID,
    roles: set[str],
    *,
    exclude_user_id: UUID | None = None,
    exclude_user_ids: set[UUID] | None = None,
    title_ar: str,
    message: str,
    notification_type: str,
) -> int:
    query = db.query(User.id).filter(
        User.organization_id == organization_id,
        User.role.in_(roles),
        User.is_active.is_(True),
    )
    excluded = set(exclude_user_ids or set())
    if exclude_user_id is not None:
        excluded.add(exclude_user_id)
    if excluded:
        query = query.filter(User.id.notin_(excluded))
    return notify_users(
        db, organization_id, [row.id for row in query.all()],
        title_ar=title_ar, message=message,
        notification_type=notification_type,
    )
