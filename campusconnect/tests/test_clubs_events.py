"""Tests for clubs, events and RSVP (TC-CLUB-*, TC-EVT-*)."""
from datetime import datetime, timedelta

from models import Club, Event, User, db
from tests.conftest import login


def test_home_page_loads(client):
    resp = client.get("/")
    assert resp.status_code == 200
    assert b"CampusConnect" in resp.data


def test_clubs_page_lists_clubs(client):
    resp = client.get("/clubs")
    assert b"Coding Club" in resp.data


def test_club_search_filters_results(client, app):
    with app.app_context():
        db.session.add(Club(name="Chess Club", category="Academic"))
        db.session.commit()
    resp = client.get("/clubs?q=chess")
    assert b"Chess Club" in resp.data
    assert b"Coding Club" not in resp.data


def test_club_detail_shows_events(client):
    resp = client.get("/clubs/1")
    assert b"Coding Club" in resp.data
    assert b"Git Workshop" in resp.data


def test_join_club_requires_login(client):
    resp = client.post("/clubs/1/join", follow_redirects=True)
    assert b"Please log in" in resp.data


def test_join_and_leave_club(client, app):
    login(client)
    resp = client.post("/clubs/1/join", follow_redirects=True)
    assert b"You joined Coding Club" in resp.data
    with app.app_context():
        assert len(User.query.filter_by(email="tina@campus.edu").first().clubs) == 1
    resp = client.post("/clubs/1/join", follow_redirects=True)
    assert b"You left Coding Club" in resp.data


def test_events_page_lists_upcoming(client):
    resp = client.get("/events")
    assert b"Git Workshop" in resp.data


def test_rsvp_and_cancel(client, app):
    login(client)
    resp = client.post("/events/1/rsvp", follow_redirects=True)
    assert b"You are attending Git Workshop" in resp.data
    resp = client.post("/events/1/rsvp", follow_redirects=True)
    assert b"RSVP cancelled" in resp.data


def test_rsvp_rejected_when_event_full(client, app):
    with app.app_context():
        event = Event.query.get(1)
        for i in range(event.capacity):
            filler = User(name=f"Filler {i}", email=f"filler{i}@campus.edu")
            filler.set_password("secret1")
            filler.events.append(event)
            db.session.add(filler)
        db.session.commit()
    login(client)
    resp = client.post("/events/1/rsvp", follow_redirects=True)
    assert b"full capacity" in resp.data


def test_unknown_club_returns_404(client):
    resp = client.get("/clubs/999")
    assert resp.status_code == 404
