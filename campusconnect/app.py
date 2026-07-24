"""CampusConnect - Club & Event Management System.

Application factory and entry point.
Run with:  python app.py
"""
import os

from flask import Flask, render_template

from models import db, Club, Event


def create_app(test_config: dict | None = None) -> Flask:
    app = Flask(__name__)
    app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY", "dev-secret-change-me")
    app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///campusconnect.db"
    app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

    if test_config:
        app.config.update(test_config)

    db.init_app(app)

    from auth import bp as auth_bp
    from main import bp as main_bp
    from admin import bp as admin_bp

    app.register_blueprint(auth_bp)
    app.register_blueprint(main_bp)
    app.register_blueprint(admin_bp)

    @app.errorhandler(404)
    def not_found(e):
        return render_template("404.html"), 404

    with app.app_context():
        db.create_all()
        if not test_config and Club.query.count() == 0:
            from seed import seed_data
            seed_data()

    return app


if __name__ == "__main__":
    create_app().run(debug=True)
