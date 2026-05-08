"""
Task management REST API routes.
Provides CRUD operations for tasks with authentication protection.
Emits WebSocket events for real-time updates on task changes.
"""

from flask import Blueprint, request, jsonify
from flask_login import login_required, current_user
from database.db import db
from models.task import Task

# Create the task API blueprint
task_bp = Blueprint('tasks', __name__)

# Reference to SocketIO instance (set in app.py)
socketio = None


def set_socketio(sio):
    """
    Set the SocketIO instance for emitting real-time events.

    Args:
        sio: The Flask-SocketIO instance.
    """
    global socketio
    socketio = sio


@task_bp.route('/tasks', methods=['GET'])
@login_required
def get_tasks():
    """
    Get all tasks for the currently logged-in user.

    Returns:
        JSON array of tasks belonging to the current user.
    """
    try:
        tasks = Task.query.filter_by(user_id=current_user.id).order_by(
            Task.created_date.desc()
        ).all()

        return jsonify({
            'success': True,
            'tasks': [task.to_dict() for task in tasks]
        }), 200

    except Exception as e:
        print(f"Error fetching tasks: {e}")
        return jsonify({'success': False, 'message': 'Failed to fetch tasks.'}), 500


@task_bp.route('/tasks', methods=['POST'])
@login_required
def add_task():
    """
    Create a new task for the current user.

    Expected JSON body:
        - title (required): Task title
        - description (optional): Task description
        - priority (optional): low, medium, or high (default: medium)
        - status (optional): pending, in_progress, or completed (default: pending)

    Returns:
        JSON object with the newly created task.
    """
    try:
        data = request.get_json()

        # Validate required fields
        if not data or not data.get('title', '').strip():
            return jsonify({
                'success': False,
                'message': 'Task title is required.'
            }), 400

        title = data['title'].strip()
        description = data.get('description', '').strip()
        priority = data.get('priority', 'medium').strip().lower()
        status = data.get('status', 'pending').strip().lower()

        # Validate priority value
        valid_priorities = ['low', 'medium', 'high']
        if priority not in valid_priorities:
            return jsonify({
                'success': False,
                'message': f'Priority must be one of: {", ".join(valid_priorities)}'
            }), 400

        # Validate status value
        valid_statuses = ['pending', 'in_progress', 'completed']
        if status not in valid_statuses:
            return jsonify({
                'success': False,
                'message': f'Status must be one of: {", ".join(valid_statuses)}'
            }), 400

        # Create the new task
        new_task = Task(
            title=title,
            description=description,
            priority=priority,
            status=status,
            user_id=current_user.id
        )

        db.session.add(new_task)
        db.session.commit()

        # Emit real-time WebSocket event
        if socketio:
            socketio.emit('task_added', {
                'message': f'New task created: {title}',
                'task': new_task.to_dict()
            }, room=f'user_{current_user.id}')

        return jsonify({
            'success': True,
            'message': 'Task created successfully!',
            'task': new_task.to_dict()
        }), 201

    except Exception as e:
        db.session.rollback()
        print(f"Error creating task: {e}")
        return jsonify({'success': False, 'message': 'Failed to create task.'}), 500


@task_bp.route('/tasks/<int:task_id>', methods=['PUT'])
@login_required
def update_task(task_id):
    """
    Update an existing task.

    Args:
        task_id: The ID of the task to update.

    Expected JSON body (all optional):
        - title: Updated task title
        - description: Updated description
        - priority: Updated priority
        - status: Updated status

    Returns:
        JSON object with the updated task.
    """
    try:
        # Find the task (must belong to current user)
        task = Task.query.filter_by(id=task_id, user_id=current_user.id).first()

        if not task:
            return jsonify({
                'success': False,
                'message': 'Task not found.'
            }), 404

        data = request.get_json()

        if not data:
            return jsonify({
                'success': False,
                'message': 'No update data provided.'
            }), 400

        # Update fields if provided
        if 'title' in data:
            title = data['title'].strip()
            if not title:
                return jsonify({
                    'success': False,
                    'message': 'Task title cannot be empty.'
                }), 400
            task.title = title

        if 'description' in data:
            task.description = data['description'].strip()

        if 'priority' in data:
            priority = data['priority'].strip().lower()
            valid_priorities = ['low', 'medium', 'high']
            if priority not in valid_priorities:
                return jsonify({
                    'success': False,
                    'message': f'Priority must be one of: {", ".join(valid_priorities)}'
                }), 400
            task.priority = priority

        if 'status' in data:
            status = data['status'].strip().lower()
            valid_statuses = ['pending', 'in_progress', 'completed']
            if status not in valid_statuses:
                return jsonify({
                    'success': False,
                    'message': f'Status must be one of: {", ".join(valid_statuses)}'
                }), 400
            task.status = status

        db.session.commit()

        # Emit real-time WebSocket event
        if socketio:
            socketio.emit('task_updated', {
                'message': f'Task updated: {task.title}',
                'task': task.to_dict()
            }, room=f'user_{current_user.id}')

        return jsonify({
            'success': True,
            'message': 'Task updated successfully!',
            'task': task.to_dict()
        }), 200

    except Exception as e:
        db.session.rollback()
        print(f"Error updating task: {e}")
        return jsonify({'success': False, 'message': 'Failed to update task.'}), 500


@task_bp.route('/tasks/<int:task_id>', methods=['DELETE'])
@login_required
def delete_task(task_id):
    """
    Delete a task.

    Args:
        task_id: The ID of the task to delete.

    Returns:
        JSON confirmation message.
    """
    try:
        # Find the task (must belong to current user)
        task = Task.query.filter_by(id=task_id, user_id=current_user.id).first()

        if not task:
            return jsonify({
                'success': False,
                'message': 'Task not found.'
            }), 404

        task_title = task.title
        task_data = task.to_dict()

        db.session.delete(task)
        db.session.commit()

        # Emit real-time WebSocket event
        if socketio:
            socketio.emit('task_deleted', {
                'message': f'Task deleted: {task_title}',
                'task': task_data
            }, room=f'user_{current_user.id}')

        return jsonify({
            'success': True,
            'message': 'Task deleted successfully!'
        }), 200

    except Exception as e:
        db.session.rollback()
        print(f"Error deleting task: {e}")
        return jsonify({'success': False, 'message': 'Failed to delete task.'}), 500
