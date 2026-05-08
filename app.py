"""
Smart Task Management System - Main Application Entry Point

A production-style task management system built with Flask, featuring:
- User authentication with Flask-Login
- RESTful task management APIs
- PostgreSQL integration via SQLAlchemy
- Analytics powered by Pandas & NumPy
- Real-time updates via Flask-SocketIO WebSockets
- Responsive frontend UI
"""

from flask import Flask
from flask_login import LoginManager
from flask_socketio import SocketIO

from config import Config
from database.db import init_db, db
from models.user import User
from routes.auth_routes import auth_bp
from routes.task_routes import task_bp, set_socketio
from routes.analytics_routes import analytics_bp
from websocket.socket_events import register_socket_events


def create_app():
    """
    Application factory function.
    Creates and configures the Flask application with all extensions.

    Returns:
        Tuple of (Flask app, SocketIO instance).
    """
    # Initialize Flask application
    app = Flask(__name__)
    app.config.from_object(Config)

    # --- Initialize Database ---
    init_db(app)

    # --- Initialize Flask-Login ---
    login_manager = LoginManager()
    login_manager.init_app(app)
    login_manager.login_view = 'auth.login'  # Redirect to login page if not authenticated
    login_manager.login_message = 'Please log in to access this page.'
    login_manager.login_message_category = 'info'

    @login_manager.user_loader
    def load_user(user_id):
        """Load user by ID for Flask-Login session management."""
        return db.session.get(User, int(user_id))

    # --- Initialize Flask-SocketIO ---
    socketio = SocketIO(app, cors_allowed_origins="*", async_mode='threading')

    # Pass SocketIO instance to task routes for emitting events
    set_socketio(socketio)

    # Register WebSocket event handlers
    register_socket_events(socketio)

    # --- Register Blueprints ---
    app.register_blueprint(auth_bp)     # Authentication routes
    app.register_blueprint(task_bp)     # Task CRUD API routes
    app.register_blueprint(analytics_bp)  # Analytics routes

    print("=" * 50)
    print("  Smart Task Management System")
    print("  Server starting...")
    print("=" * 50)

    return app, socketio


# Create the application
app, socketio = create_app()


if __name__ == '__main__':
    # Run the application with SocketIO support
    # Debug mode is enabled for development; disable in production
    socketio.run(
        app,
        host='0.0.0.0',
        port=5000,
        debug=True,
        allow_unsafe_werkzeug=True
    )
