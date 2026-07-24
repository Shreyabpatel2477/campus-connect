import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import pytest

from app import create_app
from models import Club, Event, User, db
from datetime import datetime, timedelta


@pytest.fixture
def app():
    app = create_app({
        "TESTING": True,
        "SQLALCHEMY_DATABASE_URI": "sqlite:///:memory:",
        "WTF_CSRF_ENABLED": False,
    })
    with app.app_context():
        db.create_all()
        admin = User(name="Admin", email="admin@campus.edu", is_admin=True)
        admin.set_password("admin123")
        tina = User(name="Tina Lee", email="tina@campus.edu")
        tina.set_password("123456")
        club = Club(name="Coding Club", category="Technology",
                    description="Code together.")
        event = Event(title="Git Workshop", club=club,
                      starts_at=datetime.utcnow() + timedelta(days=3),
                      location="Lab B204", capacity=2)
        db.session.add_all([admin, tina, club, event])
        db.session.commit()
    yield app


@pytest.fixture
def client(app):
    return app.test_client()


def login(client, email="tina@campus.edu", password="123456"):
    return client.post("/login", data={"email": email, "password": password},
                       follow_redirects=True)
