import re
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


def _localized_message(notification_type: str, message: str) -> tuple[str, str]:
    """Create complete English/French notification bodies while retaining record identifiers."""
    patterns = {
        "maintenance_created": (
            r"تم تسجيل طلب الصيانة رقم (.+?): (.*)",
            lambda m: (f"Maintenance request {m.group(1)} was registered: {m.group(2)}",
                       f"La demande de maintenance {m.group(1)} a été enregistrée : {m.group(2)}"),
        ),
        "work_order_created": (
            r"تم إنشاء أمر العمل رقم (.+?): (.*)",
            lambda m: (f"Work order {m.group(1)} was created: {m.group(2)}",
                       f"L'ordre de travail {m.group(1)} a été créé : {m.group(2)}"),
        ),
        "work_order_assigned": (
            r"تم إسناد أمر العمل رقم (.+?): (.*)",
            lambda m: (f"Work order {m.group(1)} was assigned to you: {m.group(2)}",
                       f"L'ordre de travail {m.group(1)} vous a été attribué : {m.group(2)}"),
        ),
        "inventory_low_stock": (
            r"انخفض رصيد الصنف (.+?) إلى (.+?)، والحد الأدنى (.+?)\.",
            lambda m: (f"Item {m.group(1)} stock is now {m.group(2)}; minimum level is {m.group(3)}.",
                       f"Le stock de l'article {m.group(1)} est maintenant de {m.group(2)} ; le seuil minimum est de {m.group(3)}."),
        ),
        "maintenance_status": (
            r"تغيرت حالة طلب الصيانة رقم (.+?) إلى: (.+)",
            lambda m: (f"Maintenance request {m.group(1)} status changed to: {m.group(2)}",
                       f"Le statut de la demande de maintenance {m.group(1)} est passé à : {m.group(2)}"),
        ),
        "work_order_status": (
            r"تغيرت حالة أمر العمل رقم (.+?) إلى: (.+)",
            lambda m: (f"Work order {m.group(1)} status changed to: {m.group(2)}",
                       f"Le statut de l'ordre de travail {m.group(1)} est passé à : {m.group(2)}"),
        ),
        "building_created": (
            r"تمت إضافة المبنى (.+?) إلى سجل المنشآت\.",
            lambda m: (f"Building {m.group(1)} was added to the facilities register.",
                       f"Le bâtiment {m.group(1)} a été ajouté au registre des installations."),
        ),
        "asset_created": (
            r"تم تسجيل الأصل (.+?) ضمن أصول المنشأة\.",
            lambda m: (f"Asset {m.group(1)} was added to the facility asset register.",
                       f"L'équipement {m.group(1)} a été ajouté au registre des actifs."),
        ),
        "space_created": (
            r"تمت إضافة مساحة جديدة للمبنى (.+?)\.",
            lambda m: (f"A new space was added to building {m.group(1)}.",
                       f"Un nouvel espace a été ajouté au bâtiment {m.group(1)}."),
        ),
        "inventory_item_created": (
            r"تمت إضافة الصنف (.+?) إلى المخزون\.",
            lambda m: (f"Inventory item {m.group(1)} was added.",
                       f"L'article {m.group(1)} a été ajouté au stock."),
        ),
        "contract_created": (
            r"تم تسجيل العقد (.+?)\.",
            lambda m: (f"Contract {m.group(1)} was registered.",
                       f"Le contrat {m.group(1)} a été enregistré."),
        ),
        "contract_updated": (
            r"تم تحديث بيانات العقد (.+?)\.",
            lambda m: (f"Contract {m.group(1)} details were updated.",
                       f"Les détails du contrat {m.group(1)} ont été mis à jour."),
        ),
        "contract_deleted": (
            r"تم حذف العقد (.+?)\.",
            lambda m: (f"Contract {m.group(1)} was deleted.",
                       f"Le contrat {m.group(1)} a été supprimé."),
        ),
        "attachment_uploaded": (
            r"تم رفع المرفق (.+?) لسجل (.+)\.",
            lambda m: (f"Attachment {m.group(1)} was uploaded to {m.group(2)}.",
                       f"La pièce jointe {m.group(1)} a été téléversée dans {m.group(2)}."),
        ),
        "attachment_deleted": (
            r"تم حذف المرفق (.+?) من سجل (.+)\.",
            lambda m: (f"Attachment {m.group(1)} was deleted from {m.group(2)}.",
                       f"La pièce jointe {m.group(1)} a été supprimée de {m.group(2)}."),
        ),
        "account_created": (
            r"تم إنشاء حسابك بنجاح\. يمكنك تسجيل الدخول وفق الصلاحيات الممنوحة لك\.",
            lambda m: ("Your account was created successfully. You can now sign in with your assigned permissions.",
                       "Votre compte a été créé avec succès. Vous pouvez vous connecter avec les autorisations qui vous ont été attribuées."),
        ),
        "account_updated": (
            r"تم تحديث بيانات حسابك أو صلاحياته\. يرجى مراجعة الصلاحيات الحالية\.",
            lambda m: ("Your account details or permissions were updated. Please review your current permissions.",
                       "Les informations ou autorisations de votre compte ont été mises à jour. Veuillez vérifier vos autorisations actuelles."),
        ),
    }
    entry = patterns.get(notification_type)
    if entry:
        match = re.fullmatch(entry[0], message)
        if match:
            return entry[1](match)
    generic = {
        "record_updated": ("A platform record was updated. Sign in to review the latest information.",
                           "Un enregistrement de la plateforme a été mis à jour. Connectez-vous pour consulter les dernières informations."),
        "record_deleted": ("A platform record was deleted. Sign in to review the activity.",
                           "Un enregistrement de la plateforme a été supprimé. Connectez-vous pour consulter l'activité."),
        "user_created": ("A new user account was created. Sign in to review user management.",
                         "Un nouveau compte utilisateur a été créé. Connectez-vous pour consulter la gestion des utilisateurs."),
        "user_updated": ("A user account or its permissions were updated.",
                         "Un compte utilisateur ou ses autorisations ont été mis à jour."),
    }
    return generic.get(notification_type, ("A new platform notification is available. Sign in to view details.",
                                             "Une nouvelle notification de la plateforme est disponible. Connectez-vous pour consulter les détails."))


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
    message_en, message_fr = _localized_message(notification_type, message)
    title_en, title_fr = NOTIFICATION_TITLE_TRANSLATIONS.get(title_ar, (None, None))
    for user_id in recipients:
        db.add(Notification(
            organization_id=organization_id,
            user_id=user_id,
            title_ar=title_ar,
            title_en=title_en,
            title_fr=title_fr,
            message=message,
            message_en=message_en,
            message_fr=message_fr,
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
