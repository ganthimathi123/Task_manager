"""
WebSocket event handlers for real-time task notifications.
Uses Flask-SocketIO for bidirectional communication between server and clients.
"""

from flask_socketio import join_room, leave_room, emit
from flask_login import current_user


def register_socket_events(socketio):
    """
    Register all WebSocket event handlers with the SocketIO instance.

    Args:
        socketio: The Flask-SocketIO instance.
    """

    @socketio.on('connect')
    def handle_connect():
        """
        Handle client connection.
        Joins the user to their personal room for targeted notifications.
        """
        if current_user.is_authenticated:
            # Join a room specific to this user for targeted events
            room = f'user_{current_user.id}'
            join_room(room)
            emit('connected', {
                'message': f'Connected successfully! Welcome, {current_user.username}.',
                'user_id': current_user.id
            })
            print(f"🔌 User {current_user.username} connected to WebSocket (room: {room})")
        else:
            print("🔌 Unauthenticated WebSocket connection attempt.")

    @socketio.on('disconnect')
    def handle_disconnect():
        """Handle client disconnection."""
        if current_user.is_authenticated:
            room = f'user_{current_user.id}'
            leave_room(room)
            print(f"🔌 User {current_user.username} disconnected from WebSocket.")

    @socketio.on('join')
    def handle_join(data):
        """
        Handle a client explicitly joining their room.

        Args:
            data: Dictionary with optional 'room' key.
        """
        if current_user.is_authenticated:
            room = f'user_{current_user.id}'
            join_room(room)
            emit('joined', {'message': f'Joined room: {room}'})

    @socketio.on('ping_server')
    def handle_ping():
        """Handle ping from client to keep connection alive."""
        emit('pong_server', {'message': 'pong'})
