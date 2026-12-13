from sqlalchemy import create_engine, event, inspect, select
from sqlalchemy.orm import declarative_base, sessionmaker, Session as OrmSession, with_loader_criteria
from app.config import settings

class AuthorizationError(Exception):
    pass

def normalize_database_url(url: str) -> str:
    """Use the installed psycopg 3 driver for provider-issued PostgreSQL URLs."""
    if url.startswith("postgres://"):
        return "postgresql+psycopg://" + url[len("postgres://"):]
    if url.startswith("postgresql://"):
        return "postgresql+psycopg://" + url[len("postgresql://"):]
    return url


DATABASE_URL = normalize_database_url(settings.database_url)
connect_args = {}
if DATABASE_URL.startswith("postgresql"):
    connect_args["options"] = "-csearch_path=bina,public"
engine = create_engine(DATABASE_URL, pool_pre_ping=True, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

@event.listens_for(OrmSession, "do_orm_execute")
def _apply_tenant_scope(execute_state):
    org_id = execute_state.session.info.get("organization_id")
    if not org_id or not execute_state.is_select: return
    from app.models import Building, BuildingSpace, Organization
    statement = execute_state.statement.options(
        with_loader_criteria(Organization, lambda row: row.id == org_id, include_aliases=True),
        with_loader_criteria(BuildingSpace, lambda row: row.building_id.in_(select(Building.id).where(Building.organization_id == org_id)), include_aliases=True),
    )
    for mapper in Base.registry.mappers:
        model = mapper.class_
        if model in (Organization, BuildingSpace) or "organization_id" not in mapper.columns: continue
        statement = statement.options(with_loader_criteria(model, lambda row: row.organization_id == org_id, include_aliases=True))
    execute_state.statement = statement

@event.listens_for(OrmSession, "before_flush")
def _validate_tenant_and_role_writes(session, flush_context, instances):
    org_id = session.info.get("organization_id")
    if not org_id: return
    from app.models import Building, BuildingSpace, Organization
    role = session.info.get("user_role", "viewer")
    manager_roles = {"admin", "manager"}
    engineer_models = {"Building", "BuildingSpace", "Asset", "MaintenanceRequest", "WorkOrder", "WorkOrderMaterial", "InventoryItem", "Contract", "Attachment"}
    technician_models = {"MaintenanceRequest", "WorkOrder", "WorkOrderMaterial", "InventoryItem", "Attachment"}
    for obj in list(session.new) + list(session.dirty) + list(session.deleted):
        model_name = type(obj).__name__
        if model_name == "Notification":
            if obj.organization_id != org_id:
                raise AuthorizationError("Notifications must belong to the active organization")
            if not session.info.get("system_notification_write") and obj.user_id != session.info.get("user_id"):
                raise AuthorizationError("Notifications can only be changed by their recipient")
            continue
        if model_name == "NotificationEmailOutbox":
            if obj.organization_id != org_id or not session.info.get("system_notification_write"):
                raise AuthorizationError("Email jobs must be created by the notification service for the active organization")
            continue
        if model_name == "AuditLog":
            continue
        if model_name == "Organization":
            if obj in session.new or (obj.id is not None and obj.id != org_id):
                raise AuthorizationError("Organization provisioning is restricted to the onboarding process")
        if role == "technician" and model_name == "InventoryItem":
            if obj in session.new or obj in session.deleted:
                raise AuthorizationError("Technicians cannot create or delete inventory items")
            changed_fields = {
                attribute.key for attribute in inspect(obj).attrs
                if attribute.history.has_changes()
            }
            if changed_fields - {"quantity"}:
                raise AuthorizationError("Technicians may only change inventory quantity through material usage")
        if role not in manager_roles:
            allowed = engineer_models if role == "engineer" else technician_models if role == "technician" else set()
            if model_name not in allowed:
                raise AuthorizationError("Your role does not permit this change")
        if obj in session.deleted: continue
        if isinstance(obj, BuildingSpace):
            owned = session.connection().execute(select(Building.id).where(Building.id == obj.building_id, Building.organization_id == org_id)).first()
            if owned is None: raise AuthorizationError("Building space must belong to the active organization")
        elif hasattr(obj, "organization_id") and obj.organization_id != org_id:
            raise AuthorizationError("Cross-organization writes are not allowed")
    from app.audit import append_audit_entries
    append_audit_entries(session)

def get_db():
    db = SessionLocal()
    try: yield db
    finally: db.close()
