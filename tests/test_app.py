# Add the project directory to the Python path for imports
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import pytest
from datetime import date, timedelta
from app import create_app, db
from models import User, Habit, HabitLog
from utils import calculate_weekly_completion, weekly_streak_progress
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

@pytest.fixture
def example_user(app):
    unique_email = f"test-{uuid.uuid4()}@example.com"
    user = User(email=unique_email, name="Test User", password=generate_password_hash("test123"))
    db.session.add(user)
    db.session.commit()
    return user

# Test creating a habit and verifying its properties
def test_create_habit(app, example_user):
    with app.app_context():
        habit = Habit(name="Exercise", frequency="mon,wed,fri", user_id=example_user.id)
        db.session.add(habit)
        db.session.commit()

        assert habit in db.session
        assert habit.name == "Exercise"

# Test habit logs and weekly completion calculations
def test_habit_log_and_completion(app, example_user):
    with app.app_context():
        habit = Habit(name="Read", frequency="mon,tue,wed", user_id=example_user.id)
        db.session.add(habit)
        db.session.commit()

        log1 = HabitLog(date=date.today(), status="checked", habit_id=habit.id)
        log2 = HabitLog(date=date.today() - timedelta(days=1), status="unchecked", habit_id=habit.id)
        db.session.add_all([log1, log2])
        db.session.commit()

        percent = calculate_weekly_completion(example_user.id)
        assert 0 <= percent <= 100

        completed, total = weekly_streak_progress(habit)
        assert completed == 1
        assert total == 2

# Test the `/new-habit` route for creating a habit
def test_new_habit_route(app, client):
    email = f"habit_{uuid.uuid4()}@test.com"

    with app.app_context():
        user = User(
            email=email,
            name="Habit Tester",
            password=generate_password_hash("test123")
        )
        db.session.add(user)
        db.session.commit()

    response = client.post("/login", data={
        "email": email,
        "password": "test123"
    }, follow_redirects=True)
    assert response.status_code == 200

    response = client.post("/new-habit", data={
        "name": "Meditate",
        "frequency": ["mon", "tue"]
    }, follow_redirects=True)
    assert response.status_code == 200

    with app.app_context():
        habit = Habit.query.filter_by(name="Meditate").first()
        assert habit is not None
        assert habit.frequency == "mon,tue"
