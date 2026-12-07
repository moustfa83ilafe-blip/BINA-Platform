from sqlalchemy import inspect, select
from app.models import AuditLog, Building

SENSITIVE_FIELDS = {"password_hash"}

def _safe(value):
    if value is None or isinstance(value, (str, int, float, bool)):
        return value
    return str(value)

def append_audit_entries(session) -> None:
    organization_id = session.info.get("organization_id")
    if not organization_id:
        return
    user_id = session.info.get("user_id")
    candidates = list(session.new) + list(session.dirty) + list(session.deleted)
    for obj in candidates:
        if isinstance(obj, AuditLog):
            continue
        state = inspect(obj)
        if getattr(obj, "id", None) is None and hasattr(obj, "id"):
            import uuid
            obj.id = uuid.uuid4()
        is_new = obj in session.new
        is_deleted = obj in session.deleted
        if not is_new and not is_deleted and not state.modified:
            continue

        old_values = {}
        new_values = {}
        if is_new or is_deleted:
            target = new_values if is_new else old_values
            for attribute in state.mapper.column_attrs:
                key = attribute.key
                if key not in SENSITIVE_FIELDS:
                    target[key] = _safe(getattr(obj, key, None))
        else:
            for attribute in state.mapper.column_attrs:
                key = attribute.key
                if key in SENSITIVE_FIELDS:
                    continue
                history = state.attrs[key].history
                if history.has_changes():
                    if history.deleted:
                        old_values[key] = _safe(history.deleted[0])
                    if history.added:
                        new_values[key] = _safe(history.added[0])

        entity_org = getattr(obj, "organization_id", None)
        if entity_org is None and hasattr(obj, "building_id"):
            entity_org = session.connection().execute(
                select(Building.organization_id).where(Building.id == obj.building_id)
            ).scalar_one_or_none()
        if entity_org != organization_id:
            continue

        action = "create" if is_new else "delete" if is_deleted else "update"
        session.add(AuditLog(
            organization_id=organization_id,
            user_id=user_id,
            action=action,
            entity_type=type(obj).__name__,
            entity_id=getattr(obj, "id", None),
            old_values=old_values or None,
            new_values=new_values or None,
        ))
