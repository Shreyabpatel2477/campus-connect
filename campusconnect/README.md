# CampusConnect — Club & Event Management System

CampusConnect is a web application that helps university students discover campus
clubs, join communities, and RSVP to events. Administrators can manage clubs and
events through a dedicated admin panel.

Built for **COSC3506 — Software Engineering** (26SP, Section S03).

## Features

- **User accounts** — register and log in with email + password (passwords stored
  as salted hashes; accounts lock after 3 failed login attempts)
- **Clubs** — browse, search, and filter clubs by category; join or leave a club
- **Events** — browse upcoming events, RSVP or cancel; capacity limits enforced
- **Personal dashboard** — see your clubs and the events you're attending
- **Admin panel** — create, edit and delete clubs and events; usage statistics
- **Validation & error handling** — friendly flash messages, custom 404 page

## Technology stack

| Area            | Technology                     |
|-----------------|--------------------------------|
| Frontend        | HTML, Bootstrap 5, Jinja2      |
| Backend         | Python 3, Flask                |
| Database        | SQLite via Flask-SQLAlchemy    |
| Testing         | pytest                         |
| Version control | Git + GitHub                   |

## Setup and running

Requires Python 3.10+.

```bash
# 1. install dependencies
pip install -r requirements.txt

# 2. run the app (creates and seeds campusconnect.db on first run)
python app.py

# 3. open http://127.0.0.1:5000 in your browser
```

### Demo accounts

| Role    | Email             | Password |
|---------|-------------------|----------|
| Admin   | admin@campus.edu  | admin123 |
| Student | tina@campus.edu   | 123456   |

## Running the tests

```bash
pytest -v
```

## Project structure

```
campusconnect/
├── app.py          # application factory + entry point
├── models.py       # SQLAlchemy models (User, Club, Event)
├── auth.py         # register / login / logout blueprint
├── main.py         # clubs, events, RSVP, dashboard blueprint
├── admin.py        # admin CRUD blueprint
├── seed.py         # demo data
├── templates/      # Jinja2 templates (Bootstrap 5 UI)
├── static/         # CSS
└── tests/          # pytest suite
```
