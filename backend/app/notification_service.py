from uuid import UUID

from sqlalchemy.orm import Session

from app.models import Notification, User


NOTIFICATION_TITLE_TRANSLATIONS = {
    "طلب صيانة جديد": ("New maintenance request", "Nouvelle demande de maintenance"),
    "تم إسناد أمر عمل إليك": ("Work order assigned to you", "Ordre de travail qui vous est attribué"),
    "أمر عمل جديد مسند إليك": ("New work order assigned to you", "Nouvel ordre de travail qui vous est attribué"),
    "إنشاء أمر عمل جديد": ("New work order created", "Nouvel ordre de travail créé"),
    "تحديث حالة طلب الصيانة": ("Maintenance request status updated", "Statut de la demande de maintenance mis à jour"),
    "تحديث حالة أمر العمل": ("Work order status updated", "Statut de l'ordre de travail mis à jour"),
    "تنبيه انخفاض المخزون": ("Low stock alert", "Alerte de stock faible"),
    "إضافة مبنى جديد": ("New building added", "Nouveau bâtiment ajouté"),
    "تسجيل أصل جديد": ("New asset registered", "Nouvel équipement enregistré"),
    "إضافة مساحة جديدة": ("New space added", "Nouvel espace ajouté"),
    "إضافة صنف مخزون جديد": ("New inventory item added", "Nouvel article ajouté au stock"),
    "تسجيل عقد جديد": ("New contract registered", "Nouveau contrat enregistré"),
    "تحديث بيانات عقد": ("Contract details updated", "Détails du contrat mis à jour"),
    "حذف عقد": ("Contract deleted", "Contrat supprimé"),
    "إضافة مستخدم جديد": ("New user added", "Nouvel utilisateur ajouté"),
    "تم إنشاء حسابك في BINA": ("Your BINA account is ready", "Votre compte BINA est prêt"),
    "تحديث حساب مستخدم": ("User account updated", "Compte utilisateur mis à jour"),
    "تم تحديث حسابك": ("Your account was updated", "Votre compte a été mis à jour"),
    "إضافة مرفق جديد": ("New attachment uploaded", "Nouvelle pièce jointe téléversée"),
    "حذف مرفق": ("Attachment deleted", "Pièce jointe supprimée"),
    "تحديث سجل في المنصة": ("Platform record updated", "Enregistrement de la plateforme mis à jour"),
    "حذف سجل من المنصة": ("Platform record deleted", "Enregistrement de la plateforme supprimé"),
}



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
            title_en=NOTIFICATION_TITLE_TRANSLATIONS.get(title_ar, (None, None))[0],
            title_fr=NOTIFICATION_TITLE_TRANSLATIONS.get(title_ar, (None, None))[1],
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
