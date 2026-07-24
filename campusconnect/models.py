"""Database models for CampusConnect."""
from datetime import datetime

from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import check_password_hash, generate_password_hash

db = SQLAlchemy()

# association table: which users joined which clubs
memberships = db.Table(
    "memberships",
    db.Column("user_id", db.Integer, db.ForeignKey("user.id"), primary_key=True),
    db.Column("club_id", db.Integer, db.ForeignKey("club.id"), primary_key=True),
)

# association table: which users RSVP'd to which events
rsvps = db.Table(
    "rsvps",
    db.Column("user_id", db.Integer, db.ForeignKey("user.id"), primary_key=True),
    db.Column("event_id", db.Integer, db.ForeignKey("event.id"), primary_key=True),
)


class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(80), nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password_hash = db.Column(db.String(256), nullable=False)
    is_admin = db.Column(db.Boolean, default=False)
    failed_logins = db.Column(db.Integer, default=0)
    locked = db.Column(db.Boolean, default=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    clubs = db.relationship("Club", secondary=memberships, back_populates="members")
    events = db.relationship("Event", secondary=rsvps, back_populates="attendees")

    def set_password(self, password: str) -> None:
        self.password_hash = generate_password_hash(password)

    def check_password(self, password: str) -> bool:
        return check_password_hash(self.password_hash, password)


class Club(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(120), unique=True, nullable=False)
    category = db.Column(db.String(60), nullable=False, default="General")
    description = db.Column(db.Text, default="")
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    members = db.relationship("User", secondary=memberships, back_populates="clubs")
    events = db.relationship("Event", back_populates="club", cascade="all, delete-orphan")


class Event(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(140), nullable=False)
    description = db.Column(db.Text, default="")
    location = db.Column(db.String(140), default="TBA")
    starts_at = db.Column(db.DateTime, nullable=False)
    capacity = db.Column(db.Integer, default=50)
    club_id = db.Column(db.Integer, db.ForeignKey("club.id"), nullable=False)

    club = db.relationship("Club", back_populates="events")
    attendees = db.relationship("User", secondary=rsvps, back_populates="events")

    @property
    def is_full(self) -> bool:
        return len(self.attendees) >= self.capacity
