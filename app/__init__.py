from __future__ import annotations
import click
from flask import Flask, redirect, url_for
from .extensions import init_app as init_extensions
from .config import Config


def create_app() -> Flask:
    app = Flask(__name__)
    app.config.from_object(Config())
    init_extensions(app)

    from .extensions import db
    from .models import User
    from werkzeug.security import generate_password_hash

    @app.cli.command("seed")
    def seed_command():
        """Seed admin user."""
        if User.query.filter_by(username="admin").first():
            click.echo("Admin already exists.")
            return
        admin = User(username="admin", password_hash=generate_password_hash("admin"))
        db.session.add(admin)
        db.session.commit()
        click.echo("Seeded admin/admin.")

    from .blueprints.dashboard import bp as dashboard_bp
    from .blueprints.admin import bp as admin_bp
    from .blueprints.completions import bp as completions_bp
    from .blueprints.auth import bp as auth_bp
    from .blueprints.chore_ai import bp as chore_ai_bp

    app.register_blueprint(dashboard_bp, url_prefix="/dashboard")
    app.register_blueprint(admin_bp, url_prefix="/admin")
    app.register_blueprint(completions_bp, url_prefix="/completions")
    app.register_blueprint(auth_bp, url_prefix="/auth")
    app.register_blueprint(chore_ai_bp, url_prefix="/chores")

    @app.route("/")
    def _root():
        return redirect(url_for("dashboard.index"))

    return app
