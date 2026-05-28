import copy

import pytest
from fastapi.testclient import TestClient

from src.app import app, activities

original_activities = copy.deepcopy(activities)


@pytest.fixture(autouse=True)
def reset_activities():
    activities.clear()
    activities.update(copy.deepcopy(original_activities))
    yield


@pytest.fixture
def client():
    return TestClient(app)


def test_get_activities_returns_all_activities(client):
    response = client.get("/activities")

    assert response.status_code == 200
    data = response.json()
    assert "Chess Club" in data
    assert data["Chess Club"]["participants"] == ["michael@mergington.edu", "daniel@mergington.edu"]


def test_signup_for_activity_adds_participant(client):
    response = client.post(
        "/activities/Chess%20Club/signup",
        params={"email": "new@student.com"},
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Signed up new@student.com for Chess Club"
    assert "new@student.com" in activities["Chess Club"]["participants"]


def test_signup_for_activity_returns_400_for_duplicate_registration(client):
    client.post(
        "/activities/Chess%20Club/signup",
        params={"email": "new@student.com"},
    )

    response = client.post(
        "/activities/Chess%20Club/signup",
        params={"email": "new@student.com"},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Student already signed up"


def test_remove_participant_from_activity(client):
    response = client.delete(
        "/activities/Chess%20Club/participants",
        params={"email": "michael@mergington.edu"},
    )

    assert response.status_code == 200
    assert response.json()["message"] == "Removed michael@mergington.edu from Chess Club"
    assert "michael@mergington.edu" not in activities["Chess Club"]["participants"]


def test_remove_missing_participant_returns_404(client):
    response = client.delete(
        "/activities/Chess%20Club/participants",
        params={"email": "missing@student.com"},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Participant not found"
