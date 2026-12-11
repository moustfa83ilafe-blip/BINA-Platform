import hashlib
import os
import re
from pathlib import Path
from urllib.parse import quote
from uuid import UUID, uuid4

from fastapi import APIRouter, Depends, File, HTTPException, Query, UploadFile, status
from fastapi.responses import Response
from sqlalchemy.orm import Session

from app.database import get_db
from app.dependencies import get_current_user
from app.models import Asset, Attachment, Building, MaintenanceRequest, User, WorkOrder
from app.notification_service import notify_roles
from app.schemas.attachment import AttachmentResponse

router = APIRouter(prefix="/attachments", tags=["Attachments"])

MAX_FILE_SIZE = 10 * 1024 * 1024
# Retained for backwards-compatible test fixtures; uploads are stored in PostgreSQL.
UPLOAD_DIR = Path(os.getenv("BINA_UPLOAD_DIR", "/app/private_uploads"))
ALLOWED_TYPES = {
    ".pdf": ("application/pdf", lambda b: b.startswith(b"%PDF-")),
    ".png": ("image/png", lambda b: b.startswith(b"\x89PNG\r\n\x1a\n")),
    ".jpg": ("image/jpeg", lambda b: b.startswith(b"\xff\xd8\xff")),
    ".jpeg": ("image/jpeg", lambda b: b.startswith(b"\xff\xd8\xff")),
    ".webp": ("image/webp", lambda b: len(b) >= 12 and b[:4] == b"RIFF" and b[8:12] == b"WEBP"),
}
ENTITY_MODELS = {
    "building": Building,
    "asset": Asset,
    "maintenance": MaintenanceRequest,
    "work_order": WorkOrder,
}


def _owned_entity(db: Session, entity_type: str, entity_id: UUID, organization_id: UUID):
    model = ENTITY_MODELS.get(entity_type)
    if model is None:
        raise HTTPException(status_code=422, detail="Unsupported attachment record type")
    record = db.query(model).filter(
        model.id == entity_id,
        model.organization_id == organization_id,
    ).first()
    if record is None:
        raise HTTPException(status_code=404, detail="Record not found")
    return record


def _require_technician_assignment(entity_type: str, entity, user: User) -> None:
    if user.role == "technician" and (
        entity_type != "work_order" or entity.assigned_to != user.id
    ):
        raise HTTPException(status_code=404, detail="Record not found")


def _safe_display_name(name: str) -> str:
    cleaned = Path(name or "attachment").name
    cleaned = re.sub(r"[^\w.() -]", "_", cleaned, flags=re.UNICODE).strip(" .")
    return (cleaned or "attachment")[:255]


@router.post("/", response_model=AttachmentResponse, status_code=status.HTTP_201_CREATED)
async def upload_attachment(
    entity_type: str = Query(...),
    entity_id: UUID = Query(...),
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if user.role not in {"admin", "manager", "engineer", "technician"}:
        raise HTTPException(status_code=403, detail="Your role cannot upload attachments")
    entity = _owned_entity(db, entity_type, entity_id, user.organization_id)
    _require_technician_assignment(entity_type, entity, user)

    extension = Path(file.filename or "").suffix.lower()
    allowed = ALLOWED_TYPES.get(extension)
    if allowed is None:
        raise HTTPException(status_code=415, detail="Only PDF, PNG, JPG and WEBP files are allowed")

    content = await file.read(MAX_FILE_SIZE + 1)
    await file.close()
    if not content or len(content) > MAX_FILE_SIZE:
        raise HTTPException(status_code=413, detail="File must be between 1 byte and 10 MB")
    expected_type, signature_check = allowed
    if not signature_check(content):
        raise HTTPException(status_code=415, detail="File content does not match its allowed file type")

    attachment = Attachment(
        organization_id=user.organization_id,
        uploaded_by=user.id,
        entity_type=entity_type,
        entity_id=entity_id,
        original_filename=_safe_display_name(file.filename or "attachment"),
        stored_filename=f"{uuid4().hex}{extension}",
        content_type=expected_type,
        file_size=len(content),
        sha256=hashlib.sha256(content).hexdigest(),
        content=content,
    )
    db.add(attachment)
    notify_roles(
        db, user.organization_id, {"admin", "manager", "engineer"}, exclude_user_id=user.id,
        title_ar="إضافة مرفق جديد",
        message=f"تم رفع المرفق {attachment.original_filename} لسجل {entity_type}.",
        notification_type="attachment_uploaded",
    )
    try:
        db.commit()
        db.refresh(attachment)
    except Exception:
        db.rollback()
        raise
    return attachment


@router.get("/", response_model=list[AttachmentResponse])
def list_attachments(
    entity_type: str = Query(...),
    entity_id: UUID = Query(...),
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    entity = _owned_entity(db, entity_type, entity_id, user.organization_id)
    _require_technician_assignment(entity_type, entity, user)
    return db.query(Attachment).filter(
        Attachment.organization_id == user.organization_id,
        Attachment.entity_type == entity_type,
        Attachment.entity_id == entity_id,
    ).order_by(Attachment.created_at.desc()).all()


@router.get("/{attachment_id}/download")
def download_attachment(
    attachment_id: UUID,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    attachment = db.query(Attachment).filter(
        Attachment.id == attachment_id,
        Attachment.organization_id == user.organization_id,
    ).first()
    if attachment is None:
        raise HTTPException(status_code=404, detail="Attachment not found")
    if user.role == "technician":
        if attachment.entity_type != "work_order":
            raise HTTPException(status_code=404, detail="Attachment not found")
        assigned_order = db.query(WorkOrder).filter(
            WorkOrder.id == attachment.entity_id,
            WorkOrder.organization_id == user.organization_id,
            WorkOrder.assigned_to == user.id,
        ).first()
        if assigned_order is None:
            raise HTTPException(status_code=404, detail="Attachment not found")
    if attachment.content is None:
        raise HTTPException(status_code=410, detail="Legacy attachment bytes are unavailable; upload the file again")
    if len(attachment.content) != attachment.file_size or hashlib.sha256(attachment.content).hexdigest() != attachment.sha256:
        raise HTTPException(status_code=500, detail="Stored attachment integrity check failed")
    filename = quote(attachment.original_filename, safe="")
    return Response(
        content=attachment.content,
        media_type=attachment.content_type,
        headers={
            "Content-Disposition": f"attachment; filename*=UTF-8''{filename}",
            "X-Content-Type-Options": "nosniff",
            "Cache-Control": "no-store",
        },
    )


@router.delete("/{attachment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_attachment(
    attachment_id: UUID,
    db: Session = Depends(get_db),
    user: User = Depends(get_current_user),
):
    if user.role not in {"admin", "manager", "engineer", "technician"}:
        raise HTTPException(status_code=403, detail="Your role cannot delete attachments")
    attachment = db.query(Attachment).filter(
        Attachment.id == attachment_id,
        Attachment.organization_id == user.organization_id,
    ).first()
    if attachment is None:
        raise HTTPException(status_code=404, detail="Attachment not found")
    if user.role == "technician":
        if attachment.entity_type != "work_order" or attachment.uploaded_by != user.id:
            raise HTTPException(status_code=404, detail="Attachment not found")
        assigned_order = db.query(WorkOrder).filter(
            WorkOrder.id == attachment.entity_id,
            WorkOrder.organization_id == user.organization_id,
            WorkOrder.assigned_to == user.id,
        ).first()
        if assigned_order is None:
            raise HTTPException(status_code=404, detail="Attachment not found")
    notify_roles(
        db, user.organization_id, {"admin", "manager", "engineer"}, exclude_user_id=user.id,
        title_ar="حذف مرفق",
        message=f"تم حذف المرفق {attachment.original_filename} من سجل {attachment.entity_type}.",
        notification_type="attachment_deleted",
    )
    db.delete(attachment)
    db.commit()
    return None
