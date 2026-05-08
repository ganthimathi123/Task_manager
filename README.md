# Smart Task Management System

A production-grade, full-stack Task Management application built with Python Flask, PostgreSQL, and real-time WebSockets.

## 🚀 Features

- **Robust Authentication**: Secure user registration, login, and session management using Flask-Login and Werkzeug.
- **RESTful Task Management**: Complete CRUD operations (Create, Read, Update, Delete) for personal tasks.
- **Real-Time Updates**: Instant UI notifications and task list synchronization via Flask-SocketIO (WebSockets).
- **Data Analytics**: A dynamic dashboard featuring task statistics computed with Pandas and NumPy.
- **Premium UI**: Responsive, card-based design with modern aesthetics, glassmorphism, and smooth animations.
- **PostgreSQL Integration**: Scalable data storage using SQLAlchemy ORM.

## 🛠️ Tech Stack

- **Backend**: Python, Flask, Flask-SQLAlchemy, Flask-SocketIO, Flask-Login
- **Data Science**: Pandas, NumPy
- **Database**: PostgreSQL
- **Frontend**: HTML5, Vanilla CSS3, JavaScript (ES6+)

## 📁 Project Structure

```text
smart-task-manager/
│
├── app.py                  # Main entry point
├── config.py               # Configuration settings
├── requirements.txt        # Dependencies
├── .env.example            # Environment variables template
│
├── models/                 # SQLAlchemy Database Models
│   ├── user.py
│   └── task.py
│
├── routes/                 # Blueprint-based API Routes
│   ├── auth_routes.py
│   ├── task_routes.py
│   └── analytics_routes.py
│
├── templates/              # HTML Templates
│   ├── login.html
│   ├── register.html
│   └── dashboard.html
│
├── static/                 # Static Assets
│   ├── css/style.css
│   └── js/app.js
│
├── websocket/              # Socket.IO Event Handlers
│   └── socket_events.py
│
└── database/               # DB Initialization Logic
    └── db.py
```

## ⚙️ Installation & Setup

### 1. Prerequisites
- Python 3.8+
- PostgreSQL installed and running

### 2. Clone the repository
```bash
git clone <repository-url>
cd smart-task-manager
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Database Setup
Create a PostgreSQL database named `smart_task_db`.

### 5. Environment Configuration
Create a `.env` file from the template:
```bash
cp .env.example .env
```
Update the `DATABASE_URL` and `SECRET_KEY` in `.env`.

### 6. Run the Application
```bash
python app.py
```
The application will be available at `http://localhost:5000`.

## 📡 API Endpoints

### Authentication
- `POST /register`: Register a new user
- `POST /login`: Authenticate and start session
- `GET /logout`: End session

### Tasks (REST API)
- `GET /tasks`: Fetch all tasks for logged-in user
- `POST /tasks`: Create a new task
- `PUT /tasks/<id>`: Update an existing task
- `DELETE /tasks/<id>`: Delete a task

### Analytics
- `GET /analytics`: Retrieve JSON data for dashboard statistics

## 📝 License
This project is open-source and available under the MIT License.
