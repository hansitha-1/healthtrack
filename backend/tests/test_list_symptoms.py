from datetime import datetime, timedelta, timezone

from app.models import SymptomLog


def add_log(client, patient_id, description, severity=5):
    """Helper: create a log through the API."""
    return client.post(
        "/symptoms",
        json={
            "patient_id": patient_id,
            "description": description,
            "severity": severity,
        },
    )


def test_logs_are_sorted_ascending_by_timestamp(client, session_factory):
    base = datetime(2026, 12, 1, tzinfo=timezone.utc)
    db = session_factory()
    # Insert deliberately OUT of order: third, first, second.
    for days, description in [(3, "third"), (1, "first"), (2, "second")]:
        db.add(
            SymptomLog(
                patient_id=1,
                description=description,
                severity=5,
                timestamp=base + timedelta(days=days),
            )
        )
    db.commit()
    db.close()

    response = client.get("/symptoms/1")

    assert response.status_code == 200
    assert [log["description"] for log in response.json()] == [
        "first",
        "second",
        "third",
    ]


def test_five_logs_are_stored_with_unique_timestamps(client):
    for i in range(5):
        assert add_log(client, 1, f"Symptom {i}", severity=i + 1).status_code == 201

    logs = client.get("/symptoms/1").json()

    assert len(logs) == 5
    timestamps = [log["timestamp"] for log in logs]
    assert len(set(timestamps)) == 5
    assert timestamps == sorted(timestamps)


def test_only_returns_logs_for_requested_patient(client):
    add_log(client, 1, "Patient one headache")
    add_log(client, 2, "Patient two cough")

    logs = client.get("/symptoms/1").json()

    assert len(logs) == 1
    assert logs[0]["patient_id"] == 1
    assert logs[0]["description"] == "Patient one headache"


def test_patient_with_no_logs_gets_empty_list(client):
    response = client.get("/symptoms/999")

    assert response.status_code == 200
    assert response.json() == []


def test_invalid_patient_id_is_rejected(client):
    assert client.get("/symptoms/0").status_code == 422
    assert client.get("/symptoms/abc").status_code == 422