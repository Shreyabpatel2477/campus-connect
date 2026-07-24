"""Seed the database with demo data (admin account, clubs, events)."""
from datetime import datetime, timedelta

from models import Club, Event, User, db


def seed_data():
    admin = User(name="Admin User", email="admin@campus.edu", is_admin=True)
    admin.set_password("admin123")

    tina = User(name="Tina Lee", email="tina@campus.edu")
    tina.set_password("123456")

    clubs = [
        Club(name="Coding Club", category="Technology",
             description="Weekly coding challenges, hackathons and workshops on "
                         "modern software development."),
        Club(name="Swimming Club", category="Sports",
             description="Training sessions and friendly competitions for all "
                         "swimming levels."),
        Club(name="Photography Society", category="Arts",
             description="Photo walks, editing workshops and an annual campus "
                         "exhibition."),
        Club(name="Debate Society", category="Academic",
             description="Sharpen your public speaking with weekly debates and "
                         "regional tournaments."),
        Club(name="Music Ensemble", category="Arts",
             description="Open jam sessions, choir practice and end-of-term "
                         "concerts."),
    ]

    now = datetime.utcnow()
    events = [
        Event(title="Intro to Git & GitHub", club=clubs[0],
              starts_at=now + timedelta(days=3, hours=2),
              location="Lab B204", capacity=30,
              description="Hands-on workshop covering branches, pull requests "
                          "and code review."),
        Event(title="Spring Hackathon Kickoff", club=clubs[0],
              starts_at=now + timedelta(days=10),
              location="Main Auditorium", capacity=120,
              description="24-hour hackathon. Teams of up to 4. Prizes for the "
                          "top three projects."),
        Event(title="Freestyle Technique Clinic", club=clubs[1],
              starts_at=now + timedelta(days=5, hours=4),
              location="Campus Pool", capacity=20,
              description="Coached session focusing on stroke efficiency."),
        Event(title="Golden Hour Photo Walk", club=clubs[2],
              starts_at=now + timedelta(days=7, hours=1),
              location="Waterfront Trail", capacity=15,
              description="Bring any camera. We meet at the fountain."),
        Event(title="Open Debate Night", club=clubs[3],
              starts_at=now + timedelta(days=4),
              location="Room H110", capacity=40,
              description="Motion announced on the night. Spectators welcome."),
    ]

    db.session.add_all([admin, tina, *clubs, *events])
    db.session.commit()
    print("Seeded demo data: 2 users, 5 clubs, 5 events.")
