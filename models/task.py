"""
Task model for managing user tasks.
Each task belongs to a specific user and has priority, status, and timestamps.
"""

from datetime import datetime, timezone
from database.db import db


class Task(db.Model):
    """
    Task model representing a user's task.

    Attributes:
        id: Primary key, unique identifier for each task.
        title: Title of the task.
        description: Detailed description of the task.
        priority: Priority level (low, medium, high).
        status: Current status (pending, in_progress, completed).
        created_date: Timestamp when the task was created.
        user_id: Foreign key linking the task to a user.
    """

    __tablename__ = 'tasks'

    id = db.Column(db.Integer, primary_key=True)
    title = db.Column(db.String(200), nullable=False)
    description = db.Column(db.Text, nullable=True, default='')
    priority = db.Column(db.String(20), nullable=False, default='medium')
    status = db.Column(db.String(20), nullable=False, default='pending')
    created_date = db.Column(db.DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)

    def to_dict(self):
        """Convert task to dictionary for JSON serialization."""
        return {
            'id': self.id,
            'title': self.title,
            'description': self.description,
            'priority': self.priority,
            'status': self.status,
            'created_date': self.created_date.isoformat(),
            'user_id': self.user_id
        }

    def __repr__(self):
        return f'<Task {self.title}>'
