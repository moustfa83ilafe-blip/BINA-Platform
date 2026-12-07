from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, ConfigDict


class AttachmentResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    organization_id: UUID
    uploaded_by: UUID
    entity_type: str
    entity_id: UUID
    original_filename: str
    content_type: str
    file_size: int
    sha256: str
    created_at: datetime
