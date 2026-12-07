from sqlalchemy import create_engine, event, select
from sqlalchemy.orm import declarative_base, sessionmaker, Session as OrmSession, with_loader_criteria
from app.config import settings

connect_args = {}
if settings.database_url.startswith("postgresql"):
    connect_args["options"] = "-csearch_path=bina,public"
engine = create_engine(settings.database_url, pool_pre_ping=True, connect_args=connect_args)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

@event.listens_for(OrmSession, "do_orm_execute")
def _apply_tenant_scope(execute_state):
    org_id = execute_state.session.info.get("organization_id")
    if not org_id or not execute_state.is_select:
        return
    from app.models import Building, BuildingSpace, Organization
    statement = execute_state.statement.options(
        with_loader_criteria(Organization, lambda row: row.id == org_id, include_aliases=True),
        with_loader_criteria(BuildingSpace, lambda row: row.building_id.in_(select(Building.id).where(Building.organization_id == org_id)), include_aliases=True),
    )
    for mapper in Base.registry.mappers:
        model = mapper.class_
        if model in (Organization, BuildingSpace) or "organization_id" not in mapper.columns:
            continue
        statement = statement.options(with_loader_criteria(model, lambda row: row.organization_id == org_id, include_aliases=True))
    execute_state.statement = statement

@event.listens_for(OrmSession, "before_flush")
def _validate_tenant_writes(session, flush_context, instances):
    org_id = session.info.get("organization_id")
    if not org_id:
        return
    from app.models import Building, BuildingSpace, Organization
    for obj in list(session.new) + list(session.dirty):
        if isinstance(obj, Organization):
            if obj.id is not None and obj.id != org_id:
                raise ValueError("Cross-organization writes are not allowed")
        elif isinstance(obj, BuildingSpace):
            owned = session.connection().execute(select(Building.id).where(Building.id == obj.building_id, Building.organization_id == org_id)).first()
            if owned is None:
                raise ValueError("Building space must belong to the active organization")
        elif hasattr(obj, "organization_id") and obj.organization_id != org_id:
            raise ValueError("Cross-organization writes are not allowed")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
