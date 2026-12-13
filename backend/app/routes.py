from datetime import timedelta

from fastapi import APIRouter, Depends, Path, Query, status
from sqlalchemy import func, select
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


@router.get("/{patient_id}/trend", response_model=list[schemas.DailySeverity])
def severity_trend(
    patient_id: int = Path(gt=0),
    days: int = Query(30, ge=1, le=365),
    db: Session = Depends(get_db),
):
    cutoff = models.utc_now() - timedelta(days=days)
    day = func.date(models.SymptomLog.timestamp)

    stmt = (
        select(
            day.label("day"),
            func.avg(models.SymptomLog.severity).label("average"),
            func.count().label("entries"),
        )
        .where(
            models.SymptomLog.patient_id == patient_id,
            models.SymptomLog.timestamp >= cutoff,
        )
        .group_by(day)
        .order_by(day)
    )

    return [
        {
            "day": row.day,
            "average_severity": round(row.average, 2),
            "entry_count": row.entries,
        }
        for row in db.execute(stmt).all()
    ]