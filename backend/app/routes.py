from fastapi import APIRouter, Depends, Path, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app import models, schemas
from app.database import get_db

router = APIRouter(prefix="/symptoms", tags=["symptoms"])


@router.post(
    "",
    response_model=schemas.SymptomCreateResponse,
    status_code=status.HTTP_201_CREATED,
)
def create_symptom(
    payload: schemas.SymptomLogCreate, db: Session = Depends(get_db)
):
    log = models.SymptomLog(**payload.model_dump())
    db.add(log)
    db.commit()
    db.refresh(log)  # reload so we get the generated id and timestamp
    return {"message": "Symptom logged successfully", "entry": log}


@router.get("/{patient_id}", response_model=list[schemas.SymptomLogRead])
def list_symptoms(
    patient_id: int = Path(gt=0), db: Session = Depends(get_db)
):
    stmt = (
        select(models.SymptomLog)
        .where(models.SymptomLog.patient_id == patient_id)
        .order_by(models.SymptomLog.timestamp.asc(), models.SymptomLog.id.asc())
    )
    return db.scalars(stmt).all()