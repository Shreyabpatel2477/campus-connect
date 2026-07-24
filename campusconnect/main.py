"""Main blueprint: home, clubs, events, dashboard."""
from datetime import datetime

from flask import Blueprint, flash, g, redirect, render_template, request, url_for

from auth import login_required
from models import Club, Event, db

bp = Blueprint("main", __name__)


@bp.route("/")
def index():
    upcoming = (Event.query.filter(Event.starts_at >= datetime.utcnow())
                .order_by(Event.starts_at).limit(4).all())
    clubs = Club.query.order_by(Club.name).limit(6).all()
    return render_template("index.html", upcoming=upcoming, clubs=clubs)


@bp.route("/clubs")
def clubs():
    q = request.args.get("q", "").strip()
    category = request.args.get("category", "").strip()
    query = Club.query
    if q:
        query = query.filter(Club.name.ilike(f"%{q}%"))
    if category:
        query = query.filter_by(category=category)
    all_clubs = query.order_by(Club.name).all()
    categories = sorted({c.category for c in Club.query.all()})
    return render_template("clubs.html", clubs=all_clubs, categories=categories,
                           q=q, selected=category)


@bp.route("/clubs/<int:club_id>")
def club_detail(club_id):
    club = Club.query.get_or_404(club_id)
    upcoming = [e for e in club.events if e.starts_at >= datetime.utcnow()]
    upcoming.sort(key=lambda e: e.starts_at)
    return render_template("club_detail.html", club=club, upcoming=upcoming)


@bp.route("/clubs/<int:club_id>/join", methods=["POST"])
@login_required
def join_club(club_id):
    club = Club.query.get_or_404(club_id)
    if club in g.user.clubs:
        g.user.clubs.remove(club)
        flash(f"You left {club.name}.", "info")
    else:
        g.user.clubs.append(club)
        flash(f"You joined {club.name}!", "success")
    db.session.commit()
    return redirect(url_for("main.club_detail", club_id=club.id))


@bp.route("/events")
def events():
    upcoming = (Event.query.filter(Event.starts_at >= datetime.utcnow())
                .order_by(Event.starts_at).all())
    return render_template("events.html", events=upcoming)


@bp.route("/events/<int:event_id>")
def event_detail(event_id):
    event = Event.query.get_or_404(event_id)
    return render_template("event_detail.html", event=event)


@bp.route("/events/<int:event_id>/rsvp", methods=["POST"])
@login_required
def rsvp(event_id):
    event = Event.query.get_or_404(event_id)
    if event in g.user.events:
        g.user.events.remove(event)
        flash(f"RSVP cancelled for {event.title}.", "info")
    elif event.is_full:
        flash("Sorry, this event is already at full capacity.", "danger")
    else:
        g.user.events.append(event)
        flash(f"You are attending {event.title}!", "success")
    db.session.commit()
    return redirect(url_for("main.event_detail", event_id=event.id))


@bp.route("/dashboard")
@login_required
def dashboard():
    my_events = sorted(g.user.events, key=lambda e: e.starts_at)
    return render_template("dashboard.html", my_clubs=g.user.clubs,
                           my_events=my_events)
