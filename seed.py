"""
Database Seeding Script
Populates the database with a test user and some sample tasks to demonstrate analytics.
"""

from app import app, db
from models.user import User
from models.task import Task
from datetime import datetime, timedelta
import random

def seed_data():
    with app.app_context():
        print("[START] Starting database seeding...")
        
        # Check if test user already exists
        test_user = User.query.filter_by(username='demo_user').first()
        if test_user:
            print("[INFO] Demo user already exists. Skipping user creation.")
        else:
            # Create a demo user
            test_user = User(username='demo_user', email='demo@example.com')
            test_user.set_password('password123')
            db.session.add(test_user)
            db.session.commit()
            print("[SUCCESS] Demo user 'demo_user' created (Password: password123).")

        # Check if tasks already exist for this user
        if Task.query.filter_by(user_id=test_user.id).first():
            print("[INFO] Demo tasks already exist. Skipping task creation.")
        else:
            # Sample data
            titles = [
                "Setup PostgreSQL database", "Design landing page", "Implement Auth API",
                "Write unit tests", "Optimize Pandas queries", "Fix WebSocket bugs",
                "Prepare project presentation", "Code review with team", "Deploy to production",
                "Update documentation"
            ]
            
            priorities = ['low', 'medium', 'high']
            statuses = ['pending', 'in_progress', 'completed']
            
            # Create 10 sample tasks
            for i in range(10):
                created_date = datetime.now() - timedelta(days=random.randint(0, 5))
                task = Task(
                    title=random.choice(titles) + f" #{i+1}",
                    description=f"This is a sample task description for {titles[i % len(titles)]}.",
                    priority=random.choice(priorities),
                    status=random.choice(statuses),
                    user_id=test_user.id,
                    created_date=created_date
                )
                db.session.add(task)
            
            db.session.commit()
            print("[SUCCESS] 10 sample tasks created.")
            
        print("[DONE] Seeding completed successfully!")

if __name__ == "__main__":
    seed_data()
