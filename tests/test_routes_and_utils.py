import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import pytest
from unittest.mock import patch
from app import create_app, db
from models import User, FriendRequest, Habit, HabitLog
from datetime import date
from werkzeug.security import generate_password_hash
import uuid

@pytest.fixture
def app():
    test_config = {
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "WTF_CSRF_ENABLED": False,
    }
    app = create_app(test_config)
    with app.app_context():
        db.drop_all()
        db.create_all()
        yield app

@pytest.fixture
def client(app):
    return app.test_client()

# Test the friend request flow between two users
def test_friend_request_flow(app, client):
    unique_alice_email = f"alice-{uuid.uuid4()}@example.com"
    unique_bob_email = f"bob-{uuid.uuid4()}@example.com"

    with app.app_context():
        alice = User(email=unique_alice_email, name="Alice", password=generate_password_hash("pass123"))
        bob = User(email=unique_bob_email, name="Bob", password=generate_password_hash("pass123"))
        db.session.add_all([alice, bob])
        db.session.commit()
        alice_id = alice.id

    # Alice sends a friend request to Bob
    client.post("/login", data={"email": unique_alice_email, "password": "pass123"}, follow_redirects=True)
    response = client.post("/friends", data={"email": unique_bob_email}, follow_redirects=True)
    assert b"Friend request sent" in response.data

    # Bob accepts the friend request
    client.post("/login", data={"email": unique_bob_email, "password": "pass123"}, follow_redirects=True)
    with app.app_context():
        req = FriendRequest.query.filter_by(sender_id=alice_id).first()
        assert req is not None
        response = client.get(f"/friend-request/{req.id}/accept", follow_redirects=True)
        assert b"Friend request accepted" in response.data  # Verify the request was accepted

# Test the `/quote` route for fetching a motivational quote
def test_quote_route(client):
    with patch("utils.requests.get") as mock_get:
        mock_get.return_value.ok = True
        mock_get.return_value.json.return_value = [{"q": "Test quote", "a": "Author"}]

        response = client.get("/quote")
        json_data = response.get_json()
        assert json_data["quote"] == "Test quote"
        assert json_data["author"] == "Author"

# Test the `/analytics` route logic
def test_analytics_logic(app, client):
    with app.app_context():
        user = User(email="stat@example.com", name="Stat", password=generate_password_hash("test123"))
        db.session.add(user)
        db.session.commit()

        habit = Habit(name="Write", frequency="mon,tue", user_id=user.id)
        db.session.add(habit)
        db.session.commit()

        log = HabitLog(date=date.today(), status="checked", habit_id=habit.id)
        db.session.add(log)
        db.session.commit()

    client.post("/login", data={"email": "stat@example.com", "password": "test123"}, follow_redirects=True)
    response = client.get("/analytics")
    assert response.status_code == 200
    assert b"Write" in response.data

# Test sending a reminder email using a mocked SendGrid client
def test_send_reminder_email_mocked(app):
    with app.app_context(), patch("utils.SendGridAPIClient.send") as mock_send:
        mock_send.return_value.status_code = 202
        from utils import send_reminder_email
        send_reminder_email("test@user.com", "Test")
        mock_send.assert_called_once()

