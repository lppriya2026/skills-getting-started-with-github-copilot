import pytest
from fastapi.testclient import TestClient
from src.app import app, activities


def test_get_activities(client: TestClient):
    """Test GET /activities returns all activities."""
    response = client.get("/activities")
    assert response.status_code == 200
    data = response.json()
    assert data == activities
    assert len(data) == 9  # Verify all activities are returned


def test_signup_valid(client: TestClient):
    """Test successful signup for an activity."""
    activity_name = "Chess Club"
    email = "test@example.com"

    # Ensure email is not already signed up
    assert email not in activities[activity_name]["participants"]

    response = client.post(f"/activities/{activity_name}/signup", params={"email": email})
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == f"Signed up {email} for {activity_name}"

    # Verify participant was added
    assert email in activities[activity_name]["participants"]


def test_signup_activity_not_found(client: TestClient):
    """Test signup for non-existent activity returns 404."""
    activity_name = "NonExistent Activity"
    email = "test@example.com"

    response = client.post(f"/activities/{activity_name}/signup", params={"email": email})
    assert response.status_code == 404
    data = response.json()
    assert data["detail"] == "Activity not found"


def test_signup_already_signed_up(client: TestClient):
    """Test signup when student is already signed up returns 400."""
    activity_name = "Chess Club"
    email = "michael@mergington.edu"  # Already in participants

    response = client.post(f"/activities/{activity_name}/signup", params={"email": email})
    assert response.status_code == 400
    data = response.json()
    assert data["detail"] == "Student is already signed up for this activity"


def test_unregister_valid(client: TestClient):
    """Test successful unregister from an activity."""
    activity_name = "Programming Class"
    email = "emma@mergington.edu"  # Already in participants

    response = client.delete(f"/activities/{activity_name}/unregister", params={"email": email})
    assert response.status_code == 200
    data = response.json()
    assert data["message"] == f"Unregistered {email} from {activity_name}"

    # Verify participant was removed
    assert email not in activities[activity_name]["participants"]


def test_unregister_activity_not_found(client: TestClient):
    """Test unregister from non-existent activity returns 404."""
    activity_name = "NonExistent Activity"
    email = "test@example.com"

    response = client.delete(f"/activities/{activity_name}/unregister", params={"email": email})
    assert response.status_code == 404
    data = response.json()
    assert data["detail"] == "Activity not found"


def test_unregister_not_registered(client: TestClient):
    """Test unregister when student is not registered returns 400."""
    activity_name = "Chess Club"
    email = "notregistered@example.com"

    response = client.delete(f"/activities/{activity_name}/unregister", params={"email": email})
    assert response.status_code == 400
    data = response.json()
    assert data["detail"] == "Student is not registered for this activity"