"""
Analytics routes for task statistics and data analysis.
Uses Pandas and NumPy for computing analytics on task data.
"""

import pandas as pd
import numpy as np
from flask import Blueprint, jsonify
from flask_login import login_required, current_user
from models.task import Task

# Create the analytics blueprint
analytics_bp = Blueprint('analytics', __name__)


@analytics_bp.route('/analytics', methods=['GET'])
@login_required
def get_analytics():
    """
    Generate analytics for the current user's tasks using Pandas and NumPy.

    Returns JSON with:
        - total_tasks: Total number of tasks
        - completed_tasks: Number of completed tasks
        - pending_tasks: Number of pending tasks
        - in_progress_tasks: Number of in-progress tasks
        - completion_percentage: Percentage of tasks completed
        - priority_breakdown: Count of tasks by priority level
        - status_breakdown: Count of tasks by status
        - recent_tasks: Last 5 tasks created
    """
    try:
        # Fetch all tasks for the current user
        tasks = Task.query.filter_by(user_id=current_user.id).all()

        # If user has no tasks, return zeros
        if not tasks:
            return jsonify({
                'success': True,
                'analytics': {
                    'total_tasks': 0,
                    'completed_tasks': 0,
                    'pending_tasks': 0,
                    'in_progress_tasks': 0,
                    'completion_percentage': 0.0,
                    'priority_breakdown': {'low': 0, 'medium': 0, 'high': 0},
                    'status_breakdown': {'pending': 0, 'in_progress': 0, 'completed': 0},
                    'recent_tasks': []
                }
            }), 200

        # Convert tasks to a Pandas DataFrame for analysis
        task_data = [task.to_dict() for task in tasks]
        df = pd.DataFrame(task_data)

        # --- Basic Counts using NumPy ---
        total_tasks = int(np.size(df['id'].values))
        completed_tasks = int(np.sum(df['status'].values == 'completed'))
        pending_tasks = int(np.sum(df['status'].values == 'pending'))
        in_progress_tasks = int(np.sum(df['status'].values == 'in_progress'))

        # --- Completion Percentage using NumPy ---
        completion_percentage = round(
            float(np.divide(completed_tasks, total_tasks) * 100) if total_tasks > 0 else 0.0,
            2
        )

        # --- Priority Breakdown using Pandas ---
        priority_counts = df['priority'].value_counts().to_dict()
        priority_breakdown = {
            'low': int(priority_counts.get('low', 0)),
            'medium': int(priority_counts.get('medium', 0)),
            'high': int(priority_counts.get('high', 0))
        }

        # --- Status Breakdown using Pandas ---
        status_counts = df['status'].value_counts().to_dict()
        status_breakdown = {
            'pending': int(status_counts.get('pending', 0)),
            'in_progress': int(status_counts.get('in_progress', 0)),
            'completed': int(status_counts.get('completed', 0))
        }

        # --- Recent Tasks (last 5) using Pandas ---
        df['created_date'] = pd.to_datetime(df['created_date'])
        recent_df = df.nlargest(5, 'created_date')
        recent_tasks = recent_df[['id', 'title', 'status', 'priority']].to_dict('records')

        return jsonify({
            'success': True,
            'analytics': {
                'total_tasks': total_tasks,
                'completed_tasks': completed_tasks,
                'pending_tasks': pending_tasks,
                'in_progress_tasks': in_progress_tasks,
                'completion_percentage': completion_percentage,
                'priority_breakdown': priority_breakdown,
                'status_breakdown': status_breakdown,
                'recent_tasks': recent_tasks
            }
        }), 200

    except Exception as e:
        print(f"Analytics error: {e}")
        return jsonify({
            'success': False,
            'message': 'Failed to generate analytics.'
        }), 500
