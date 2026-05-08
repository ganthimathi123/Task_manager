"""
Database initialization module.
Creates and configures the SQLAlchemy database instance.
"""

from flask_sqlalchemy import SQLAlchemy

# Create the SQLAlchemy database instance
# This will be initialized with the Flask app in app.py
db = SQLAlchemy()


def init_db(app):
    """
    Initialize the database with the Flask application.
    Creates all tables if they don't exist.

    Args:
        app: The Flask application instance.
    """
    db.init_app(app)

    with app.app_context():
        # Import models so SQLAlchemy knows about them
        from models.user import User  # noqa: F401
        from models.task import Task  # noqa: F401

        # Create all database tables
        db.create_all()
        print("[SUCCESS] Database tables created successfully.")
