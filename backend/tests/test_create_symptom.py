import pytest

VALID = {"patient_id": 1, "description": "Headache", "severity": 6}


def test_create_valid_symptom_returns_201(client):
    response = client.post("/symptoms", json=VALID)

    assert response.status_code == 201
    body = response.json()
    assert body["message"] == "Symptom logged successfully"
    assert body["entry"]["id"] == 1
    assert body["entry"]["description"] == "Headache"
    assert body["entry"]["severity"] == 6
    assert body["entry"]["timestamp"]  # server generated it


def test_empty_description_is_rejected(client):
    response = client.post("/symptoms", json={**VALID, "description": ""})
    assert response.status_code == 422


def test_whitespace_only_description_is_rejected(client):
    response = client.post("/symptoms", json={**VALID, "description": "   "})
    assert response.status_code == 422


@pytest.mark.parametrize("severity", [0, 11, -1, 100])
def test_severity_out_of_range_is_rejected(client, severity):
    response = client.post("/symptoms", json={**VALID, "severity": severity})
    assert response.status_code == 422


@pytest.mark.parametrize("severity", [1, 10])
def test_severity_boundaries_are_accepted(client, severity):
    response = client.post("/symptoms", json={**VALID, "severity": severity})
    assert response.status_code == 201


def test_non_numeric_severity_is_rejected(client):
    response = client.post("/symptoms", json={**VALID, "severity": "high"})
    assert response.status_code == 422


def test_missing_field_is_rejected(client):
    response = client.post("/symptoms", json={"patient_id": 1, "severity": 5})
    assert response.status_code == 422