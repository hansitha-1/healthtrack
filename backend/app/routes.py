from fastapi import APIRouter, Depends, status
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