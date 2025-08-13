# Add the project directory to the Python path for imports
import sys
import os
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

import pytest
from app import create_app, db
from models import User, Habit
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

# Test user registration, login, and logout functionality
def test_register_login_logout(client, app):
    email = f"newuser-{uuid.uuid4()}@example.com"

    response = client.post('/register', data={
        'email': email,
        'name': 'New User',
        'password': 'test123'
    }, follow_redirects=True)
    assert b'New User' in response.data

    response = client.get('/logout', follow_redirects=True)
    assert b'Login' in response.data

    response = client.post('/login', data={
        'email': email,
        'password': 'test123'
    }, follow_redirects=True)
    assert b'New User' in response.data

# Test editing and deleting a habit
def test_edit_delete_habit(client, app):
    email = f"editme-{uuid.uuid4()}@example.com"
    with app.app_context():
        user = User(
            email=email,
            name='Editor',
            password=generate_password_hash('pass123')
        )
        db.session.add(user)
        db.session.commit()

        habit = Habit(name="Old Habit", frequency="mon,tue", user_id=user.id)
        db.session.add(habit)
        db.session.commit()
        habit_id = habit.id

    client.post("/login", data={
        "email": email,
        "password": "pass123"
    }, follow_redirects=True)

    response = client.post(f'/edit/{habit_id}', data={
        'name': 'Updated Habit',
        'frequency': ['wed', 'fri']
    }, follow_redirects=True)
    assert response.status_code == 200

    with app.app_context():
        updated = Habit.query.get(habit_id)
        assert updated.name == 'Updated Habit'
        assert 'fri' in updated.frequency

        response = client.get(f'/delete/{habit_id}', follow_redirects=True)
        assert Habit.query.get(habit_id) is None
