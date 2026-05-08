"""
User model for authentication and user management.
Uses Flask-Login's UserMixin for session-based authentication.
"""

from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash
from database.db import db


class User(UserMixin, db.Model):
    """
    User model representing registered users.

    Attributes:
        id: Primary key, unique identifier for each user.
        username: Unique username for login.
        email: Unique email address.
        password_hash: Hashed password (never store plain text).
        tasks: Relationship to the user's tasks.
    """

    __tablename__ = 'users'

    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)

    # One-to-many relationship: one user can have many tasks
    tasks = db.relationship('Task', backref='owner', lazy=True, cascade='all, delete-orphan')

    def set_password(self, password):
        """
        Hash and store the user's password.

        Args:
            password: Plain text password to hash.
        """
        self.password_hash = generate_password_hash(password)

    def check_password(self, password):
        """
        Verify a password against the stored hash.

        Args:
            password: Plain text password to verify.

        Returns:
            True if password matches, False otherwise.
        """
        return check_password_hash(self.password_hash, password)

    def to_dict(self):
        """Convert user to dictionary (excluding password)."""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email
        }

    def __repr__(self):
        return f'<User {self.username}>'
