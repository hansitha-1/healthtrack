"""Fill the local database with realistic demo data.

WARNING: this DELETES every existing symptom log first.
Run from the backend folder:  python seed_demo.py
"""
from datetime import timedelta

from sqlalchemy import delete, func, select

from app import models
from app.database import Base, SessionLocal, engine

# (days_ago, hours_offset, description, severity)
PATIENT_1 = [
    (13, 0, "Headache", 7),
    (13, 3, "Nausea", 5),
    (12, 0, "Headache", 8),
    (11, 0, "Headache", 7),
    (11, 2, "Fatigue", 6),
    (10, 0, "Back pain", 6),
    (9, 0, "Fatigue", 6),
    (8, 0, "Headache", 5),
    (7, 0, "Dizziness", 5),
    (7, 4, "Fatigue", 5),
    (6, 0, "Back pain", 4),
    (5, 0, "Headache", 4),
    (4, 0, "Nausea", 3),
    (3, 0, "Fatigue", 3),
    (2, 0, "Mild headache", 2),
    (1, 0, "Back pain", 2),
    (1, 3, "Fatigue", 3),
    (0, 0, "Mild headache", 2),
]

PATIENT_2 = [
    (6, 0, "Cough", 4),
    (5, 0, "Cough", 5),
    (4, 0, "Sore throat", 6),
    (3, 0, "Fever", 7),
    (2, 0, "Cough", 5),
    (1, 0, "Sore throat", 3),
]


def seed() -> None:
    Base.metadata.create_all(bind=engine)
    now = models.utc_now().replace(minute=0, second=0, microsecond=0)

    db = SessionLocal()
    try:
        db.execute(delete(models.SymptomLog))

        for patient_id, entries in [(1, PATIENT_1), (2, PATIENT_2)]:
            for days_ago, hours, description, severity in entries:
                db.add(
                    models.SymptomLog(
                        patient_id=patient_id,
                        description=description,
                        severity=severity,
                        timestamp=now - timedelta(days=days_ago, hours=hours),
                    )
                )
        db.commit()

        total = db.scalar(select(func.count()).select_from(models.SymptomLog))
        print(f"Seeded demo data: {total} symptom logs for patients 1 and 2.")
    finally:
        db.close()


if __name__ == "__main__":
    seed()