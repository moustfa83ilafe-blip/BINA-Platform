from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session
from app.database import get_db
from app.dependencies import require_roles
from app.models import Contract, User
from app.notification_service import notify_roles
from app.schemas.contract import ContractCreate, ContractResponse, ContractUpdate

router = APIRouter(prefix="/contracts", tags=["Contracts"])

@router.get("/", response_model=list[ContractResponse])
def list_contracts(db: Session = Depends(get_db), user: User = Depends(require_roles("admin", "manager", "engineer", "technician", "staff", "viewer"))):
    return db.query(Contract).filter(Contract.organization_id == user.organization_id).order_by(Contract.created_at.desc()).all()

@router.post("/", response_model=ContractResponse, status_code=status.HTTP_201_CREATED)
def create_contract(data: ContractCreate, db: Session = Depends(get_db), user: User = Depends(require_roles("admin", "manager"))):
    if data.start_date and data.end_date and data.end_date < data.start_date:
        raise HTTPException(status_code=422, detail="Contract end date cannot precede start date")
    contract = Contract(organization_id=user.organization_id, **data.model_dump())
    db.add(contract)
    notify_roles(
        db, user.organization_id, {"admin", "manager"}, exclude_user_id=user.id,
        title_ar="تسجيل عقد جديد",
        message=f"تم تسجيل العقد {contract.contract_number}.",
        notification_type="contract_created",
    )
    try:
        db.commit()
        db.refresh(contract)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Contract number already exists in this organization")
    return contract

@router.get("/{contract_id}", response_model=ContractResponse)
def get_contract(contract_id: UUID, db: Session = Depends(get_db), user: User = Depends(require_roles("admin", "manager", "engineer", "technician", "staff", "viewer"))):
    contract = db.query(Contract).filter(Contract.id == contract_id, Contract.organization_id == user.organization_id).first()
    if contract is None:
        raise HTTPException(status_code=404, detail="Contract not found")
    return contract

@router.patch("/{contract_id}", response_model=ContractResponse)
def update_contract(contract_id: UUID, data: ContractUpdate, db: Session = Depends(get_db), user: User = Depends(require_roles("admin", "manager"))):
    contract = db.query(Contract).filter(Contract.id == contract_id, Contract.organization_id == user.organization_id).first()
    if contract is None:
        raise HTTPException(status_code=404, detail="Contract not found")
    changes = data.model_dump(exclude_unset=True)
    start = changes.get("start_date", contract.start_date)
    end = changes.get("end_date", contract.end_date)
    if start and end and end < start:
        raise HTTPException(status_code=422, detail="Contract end date cannot precede start date")
    for key, value in changes.items():
        setattr(contract, key, value)
    if changes:
        notify_roles(
            db, user.organization_id, {"admin", "manager"}, exclude_user_id=user.id,
            title_ar="تحديث بيانات عقد",
            message=f"تم تحديث بيانات العقد {contract.contract_number}.",
            notification_type="contract_updated",
        )
    try:
        db.commit()
        db.refresh(contract)
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="Contract number already exists in this organization")
    return contract

@router.delete("/{contract_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_contract(contract_id: UUID, db: Session = Depends(get_db), user: User = Depends(require_roles("admin", "manager"))):
    contract = db.query(Contract).filter(Contract.id == contract_id, Contract.organization_id == user.organization_id).first()
    if contract is None:
        raise HTTPException(status_code=404, detail="Contract not found")
    contract_number = contract.contract_number
    notify_roles(
        db, user.organization_id, {"admin", "manager"}, exclude_user_id=user.id,
        title_ar="حذف عقد",
        message=f"تم حذف العقد {contract_number}.",
        notification_type="contract_deleted",
    )
    db.delete(contract)
    try:
        db.commit()
    except IntegrityError:
        db.rollback()
        raise HTTPException(status_code=409, detail="This contract is referenced by other records and cannot be deleted")
    return None
