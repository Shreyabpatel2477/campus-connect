"""Tests for the authentication module (TC-AUTH-*)."""
from models import User, db
from tests.conftest import login


def test_register_success(client, app):
    resp = client.post("/register", data={
        "name": "New Student", "email": "new@campus.edu",
        "password": "secret1", "confirm": "secret1"},
        follow_redirects=True)
    assert b"Account created successfully" in resp.data
    with app.app_context():
        assert User.query.filter_by(email="new@campus.edu").first() is not None


def test_register_rejects_invalid_email(client):
    resp = client.post("/register", data={
        "name": "Bad Email", "email": "not-an-email",
        "password": "secret1", "confirm": "secret1"})
    assert b"valid email address" in resp.data


def test_register_rejects_short_password(client):
    resp = client.post("/register", data={
        "name": "Shorty", "email": "s@campus.edu",
        "password": "123", "confirm": "123"})
    assert b"at least 6 characters" in resp.data


def test_register_rejects_mismatched_passwords(client):
    resp = client.post("/register", data={
        "name": "Mismatch", "email": "m@campus.edu",
        "password": "secret1", "confirm": "secret2"})
    assert b"Passwords do not match" in resp.data


def test_register_rejects_duplicate_email(client):
    resp = client.post("/register", data={
        "name": "Dup", "email": "tina@campus.edu",
        "password": "secret1", "confirm": "secret1"})
    assert b"already exists" in resp.data


def test_login_success_redirects_to_dashboard(client):
    resp = login(client)
    assert b"Welcome back, Tina Lee" in resp.data
    assert b"My Dashboard" in resp.data


def test_login_wrong_password_shows_safe_error(client):
    resp = login(client, password="666666")
    assert b"do not match any accounts on file" in resp.data


def test_account_locks_after_three_failed_attempts(client, app):
    for _ in range(3):
        login(client, password="wrong")
    with app.app_context():
        assert User.query.filter_by(email="tina@campus.edu").first().locked
    resp = login(client)  # even the correct password is now rejected
    assert b"account is locked" in resp.data


def test_password_stored_hashed(app):
    with app.app_context():
        user = User.query.filter_by(email="tina@campus.edu").first()
        assert user.password_hash != "123456"
        assert user.check_password("123456")


def test_logout(client):
    login(client)
    resp = client.get("/logout", follow_redirects=True)
    assert b"You have been logged out" in resp.data
