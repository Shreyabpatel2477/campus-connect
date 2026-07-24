"""Admin blueprint: manage clubs and events (CRUD)."""
from datetime import datetime

from flask import Blueprint, flash, redirect, render_template, request, url_for

from auth import admin_required
from models import Club, Event, User, db

bp = Blueprint("admin", __name__, url_prefix="/admin")


@bp.route("/")
@admin_required
def panel():
    stats = {
        "users": User.query.count(),
        "clubs": Club.query.count(),
        "events": Event.query.count(),
    }
    return render_template("admin/panel.html", stats=stats,
                           clubs=Club.query.order_by(Club.name).all(),
                           events=Event.query.order_by(Event.starts_at).all())


def _club_from_form(club: Club | None = None):
    name = request.form.get("name", "").strip()
    category = request.form.get("category", "").strip() or "General"
    description = request.form.get("description", "").strip()
    if not name:
        flash("Club name is required.", "danger")
        return None
    existing = Club.query.filter_by(name=name).first()
    if existing and existing is not club:
        flash("A club with this name already exists.", "danger")
        return None
    club = club or Club()
    club.name, club.category, club.description = name, category, description
    return club


@bp.route("/clubs/new", methods=["GET", "POST"])
@admin_required
def new_club():
    if request.method == "POST":
        club = _club_from_form()
        if club:
            db.session.add(club)
            db.session.commit()
            flash(f"Club '{club.name}' created.", "success")
            return redirect(url_for("admin.panel"))
    return render_template("admin/club_form.html", club=None)


@bp.route("/clubs/<int:club_id>/edit", methods=["GET", "POST"])
@admin_required
def edit_club(club_id):
    club = Club.query.get_or_404(club_id)
    if request.method == "POST":
        if _club_from_form(club):
            db.session.commit()
            flash(f"Club '{club.name}' updated.", "success")
            return redirect(url_for("admin.panel"))
    return render_template("admin/club_form.html", club=club)


@bp.route("/clubs/<int:club_id>/delete", methods=["POST"])
@admin_required
def delete_club(club_id):
    club = Club.query.get_or_404(club_id)
    db.session.delete(club)
    db.session.commit()
    flash(f"Club '{club.name}' deleted.", "info")
    return redirect(url_for("admin.panel"))


def _event_from_form(event: Event | None = None):
    title = request.form.get("title", "").strip()
    club_id = request.form.get("club_id", type=int)
    starts_at = request.form.get("starts_at", "")
    location = request.form.get("location", "").strip() or "TBA"
    capacity = request.form.get("capacity", type=int) or 50
    description = request.form.get("description", "").strip()

    if not title:
        flash("Event title is required.", "danger")
        return None
    if not Club.query.get(club_id or 0):
        flash("Please choose a valid club.", "danger")
        return None
    try:
        starts = datetime.strptime(starts_at, "%Y-%m-%dT%H:%M")
    except ValueError:
        flash("Please provide a valid date and time.", "danger")
        return None
    if capacity < 1:
        flash("Capacity must be at least 1.", "danger")
        return None

    event = event or Event()
    event.title, event.club_id, event.starts_at = title, club_id, starts
    event.location, event.capacity, event.description = location, capacity, description
    return event


@bp.route("/events/new", methods=["GET", "POST"])
@admin_required
def new_event():
    if request.method == "POST":
        event = _event_from_form()
        if event:
            db.session.add(event)
            db.session.commit()
            flash(f"Event '{event.title}' created.", "success")
            return redirect(url_for("admin.panel"))
    return render_template("admin/event_form.html", event=None,
                           clubs=Club.query.order_by(Club.name).all())


@bp.route("/events/<int:event_id>/edit", methods=["GET", "POST"])
@admin_required
def edit_event(event_id):
    event = Event.query.get_or_404(event_id)
    if request.method == "POST":
        if _event_from_form(event):
            db.session.commit()
            flash(f"Event '{event.title}' updated.", "success")
            return redirect(url_for("admin.panel"))
    return render_template("admin/event_form.html", event=event,
                           clubs=Club.query.order_by(Club.name).all())


@bp.route("/events/<int:event_id>/delete", methods=["POST"])
@admin_required
def delete_event(event_id):
    event = Event.query.get_or_404(event_id)
    db.session.delete(event)
    db.session.commit()
    flash(f"Event '{event.title}' deleted.", "info")
    return redirect(url_for("admin.panel"))
