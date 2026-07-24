"""Tests for the admin module (TC-ADM-*)."""
from models import Club, Event, db
from tests.conftest import login


def admin_login(client):
    return login(client, email="admin@campus.edu", password="admin123")


def test_admin_panel_blocked_for_students(client):
    login(client)
    resp = client.get("/admin/", follow_redirects=True)
    assert b"Administrator access required" in resp.data


def test_admin_panel_blocked_for_anonymous(client):
    resp = client.get("/admin/", follow_redirects=True)
    assert b"Administrator access required" in resp.data


def test_admin_can_open_panel(client):
    admin_login(client)
    resp = client.get("/admin/")
    assert b"Admin Panel" in resp.data


def test_admin_create_club(client, app):
    admin_login(client)
    resp = client.post("/admin/clubs/new", data={
        "name": "Robotics Club", "category": "Technology",
        "description": "Build robots."}, follow_redirects=True)
    assert b"created" in resp.data
    with app.app_context():
        assert Club.query.filter_by(name="Robotics Club").first() is not None


def test_admin_create_club_requires_name(client):
    admin_login(client)
    resp = client.post("/admin/clubs/new", data={"name": "", "category": "Arts"})
    assert b"Club name is required" in resp.data


def test_admin_rejects_duplicate_club_name(client):
    admin_login(client)
    resp = client.post("/admin/clubs/new", data={
        "name": "Coding Club", "category": "Technology"})
    assert b"already exists" in resp.data


def test_admin_edit_club(client, app):
    admin_login(client)
    client.post("/admin/clubs/1/edit", data={
        "name": "Coding Club 2.0", "category": "Technology",
        "description": "Updated."}, follow_redirects=True)
    with app.app_context():
        assert Club.query.get(1).name == "Coding Club 2.0"


def test_admin_delete_club_cascades_events(client, app):
    admin_login(client)
    client.post("/admin/clubs/1/delete", follow_redirects=True)
    with app.app_context():
        assert Club.query.count() == 0
        assert Event.query.count() == 0  # events removed with their club


def test_admin_create_event_validates_date(client):
    admin_login(client)
    resp = client.post("/admin/events/new", data={
        "title": "Bad Date", "club_id": 1, "starts_at": "not-a-date",
        "capacity": 10}, follow_redirects=True)
    assert b"valid date and time" in resp.data


def test_admin_create_event(client, app):
    admin_login(client)
    resp = client.post("/admin/events/new", data={
        "title": "Python Night", "club_id": 1,
        "starts_at": "2026-09-01T18:00", "capacity": 25,
        "location": "Lab 1", "description": "Pizza + Python."},
        follow_redirects=True)
    assert b"created" in resp.data
    with app.app_context():
        assert Event.query.filter_by(title="Python Night").first() is not None
