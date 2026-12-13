from datetime import timedelta

import pytest

from app.models import SymptomLog, utc_now


def add_log(session_factory, patient_id, severity, when):
    """Helper: insert a log with an exact timestamp, straight into the database."""
    db = session_factory()
    db.add(
        SymptomLog(
            patient_id=patient_id,
            description="test",
            severity=severity,
            timestamp=when,
        )
    )
    db.commit()
    db.close()


def test_averages_severity_per_day(client, session_factory):
    two_days_ago = utc_now() - timedelta(days=2)
    yesterday = utc_now() - timedelta(days=1)
    add_log(session_factory, 1, 4, two_days_ago)
    add_log(session_factory, 1, 8, two_days_ago)
    add_log(session_factory, 1, 5, yesterday)

    response = client.get("/symptoms/1/trend")

    assert response.status_code == 200
    points = response.json()
    assert len(points) == 2
    assert points[0]["average_severity"] == 6.0  # (4 + 8) / 2
    assert points[0]["entry_count"] == 2
    assert points[1]["average_severity"] == 5.0
    assert points[1]["entry_count"] == 1


def test_days_are_in_ascending_order(client, session_factory):
    # Inserted newest first on purpose.
    add_log(session_factory, 1, 5, utc_now() - timedelta(days=1))
    add_log(session_factory, 1, 5, utc_now() - timedelta(days=3))
    add_log(session_factory, 1, 5, utc_now() - timedelta(days=2))

    days = [point["day"] for point in client.get("/symptoms/1/trend").json()]

    assert days == sorted(days)
    assert len(days) == 3


def test_entries_older_than_30_days_are_excluded(client, session_factory):
    add_log(session_factory, 1, 9, utc_now() - timedelta(days=40))
    add_log(session_factory, 1, 3, utc_now() - timedelta(days=1))

    points = client.get("/symptoms/1/trend").json()

    assert len(points) == 1
    assert points[0]["average_severity"] == 3.0


def test_days_parameter_widens_the_window(client, session_factory):
    add_log(session_factory, 1, 9, utc_now() - timedelta(days=40))

    assert client.get("/symptoms/1/trend").json() == []
    assert len(client.get("/symptoms/1/trend?days=60").json()) == 1


def test_only_includes_requested_patient(client, session_factory):
    when = utc_now() - timedelta(days=1)
    add_log(session_factory, 1, 2, when)
    add_log(session_factory, 2, 10, when)

    points = client.get("/symptoms/1/trend").json()

    assert len(points) == 1
    assert points[0]["average_severity"] == 2.0


def test_patient_with_no_logs_gets_empty_list(client):
    response = client.get("/symptoms/999/trend")

    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.parametrize("days", [0, 366])
def test_invalid_days_is_rejected(client, days):
    assert client.get(f"/symptoms/1/trend?days={days}").status_code == 422