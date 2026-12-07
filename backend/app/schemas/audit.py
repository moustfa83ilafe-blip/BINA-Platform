from datetime import datetime
from uuid import UUID
from pydantic import BaseModel, ConfigDict

class AuditLogResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    organization_id: UUID
    user_id: UUID | None = None
    action: str
    entity_type: str
    entity_id: UUID | None = None
    old_values: dict | None = None
    new_values: dict | None = None
    created_at: datetime
