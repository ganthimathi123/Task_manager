/**
 * Smart Task Management System - Frontend Logic
 * Handles API interactions, UI updates, and WebSocket events.
 */

document.addEventListener('DOMContentLoaded', () => {
    // --- State Management ---
    let tasks = [];
    let socket = null;

    // --- DOM Elements ---
    const taskList = document.getElementById('taskList');
    const taskForm = document.getElementById('taskForm');
    const taskModal = document.getElementById('taskModal');
    const showAddTaskBtn = document.getElementById('showAddTaskModal');
    const closeModalBtns = document.querySelectorAll('.close-modal');
    const refreshAnalyticsBtn = document.getElementById('refreshAnalytics');
    
    // Analytics elements
    const totalTasksEl = document.getElementById('totalTasks');
    const completedTasksEl = document.getElementById('completedTasks');
    const pendingTasksEl = document.getElementById('pendingTasks');
    const completionRateEl = document.getElementById('completionRate');

    // --- Initialization ---
    initApp();

    function initApp() {
        fetchTasks();
        fetchAnalytics();
        initWebSockets();
        setupEventListeners();
    }

    // --- Event Listeners ---
    function setupEventListeners() {
        // Modal toggles
        showAddTaskBtn.addEventListener('click', () => openModal());
        closeModalBtns.forEach(btn => btn.addEventListener('click', closeModal));
        
        // Close modal on outside click
        window.addEventListener('click', (e) => {
            if (e.target === taskModal) closeModal();
        });

        // Form submission
        taskForm.addEventListener('submit', handleTaskSubmit);

        // Refresh analytics
        refreshAnalyticsBtn.addEventListener('click', fetchAnalytics);
    }

    // --- API Interactions ---

    /**
     * Fetch all tasks for the current user
     */
    async function fetchTasks() {
        try {
            const response = await fetch('/tasks');
            const data = await response.json();
            
            if (data.success) {
                tasks = data.tasks;
                renderTasks();
            } else {
                showNotification('Error', data.message || 'Failed to load tasks', 'error');
            }
        } catch (error) {
            console.error('Fetch error:', error);
            showNotification('Error', 'Connection failed', 'error');
        }
    }

    /**
     * Fetch analytics data
     */
    async function fetchAnalytics() {
        try {
            const response = await fetch('/analytics');
            const data = await response.json();
            
            if (data.success) {
                updateAnalyticsUI(data.analytics);
            }
        } catch (error) {
            console.error('Analytics error:', error);
        }
    }

    /**
     * Create or Update a task
     */
    async function handleTaskSubmit(e) {
        e.preventDefault();
        
        const id = document.getElementById('taskId').value;
        const taskData = {
            title: document.getElementById('taskTitle').value,
            description: document.getElementById('taskDescription').value,
            priority: document.getElementById('taskPriority').value,
            status: document.getElementById('taskStatus').value
        };

        const method = id ? 'PUT' : 'POST';
        const url = id ? `/tasks/${id}` : '/tasks';

        try {
            const saveBtn = document.getElementById('saveTaskBtn');
            const originalText = saveBtn.innerText;
            saveBtn.disabled = true;
            saveBtn.innerText = 'Saving...';

            const response = await fetch(url, {
                method: method,
                headers: { 'Content-Type': 'application/json' },
                body: JSON.stringify(taskData)
            });
            
            const data = await response.json();
            
            if (data.success) {
                closeModal();
                fetchTasks(); // Refresh list
                fetchAnalytics(); // Refresh analytics
                showNotification('Success', data.message, 'success');
            } else {
                showNotification('Error', data.message, 'error');
            }
            
            saveBtn.disabled = false;
            saveBtn.innerText = originalText;
        } catch (error) {
            console.error('Submit error:', error);
            showNotification('Error', 'Failed to save task', 'error');
        }
    }

    /**
     * Delete a task
     */
    window.deleteTask = async function(id) {
        if (!confirm('Are you sure you want to delete this task?')) return;

        try {
            const response = await fetch(`/tasks/${id}`, { method: 'DELETE' });
            const data = await response.json();
            
            if (data.success) {
                fetchTasks();
                fetchAnalytics();
                showNotification('Deleted', 'Task removed successfully', 'success');
            }
        } catch (error) {
            console.error('Delete error:', error);
        }
    };

    // --- UI Rendering ---

    function renderTasks() {
        if (tasks.length === 0) {
            taskList.innerHTML = `
                <div class="loading-state">
                    <p>No tasks found. Click "Add Task" to get started!</p>
                </div>
            `;
            return;
        }

        taskList.innerHTML = tasks.map(task => `
            <div class="task-card priority-${task.priority}">
                <div class="task-priority-line"></div>
                <div class="task-header">
                    <span class="badge badge-${task.status}">${task.status.replace('_', ' ')}</span>
                    <div class="task-actions">
                        <button class="btn-icon" onclick="editTask(${task.id})" title="Edit">
                            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><path d="M11 4H4a2 2 0 0 0-2 2v14a2 2 0 0 0 2 2h14a2 2 0 0 0 2-2v-7"/><path d="M18.5 2.5a2.121 2.121 0 0 1 3 3L12 15l-4 1 1-4 9.5-9.5z"/></svg>
                        </button>
                        <button class="btn-icon" onclick="deleteTask(${task.id})" title="Delete">
                            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><polyline points="3 6 5 6 21 6"/><path d="M19 6v14a2 2 0 0 1-2 2H7a2 2 0 0 1-2-2V6m3 0V4a2 2 0 0 1 2-2h4a2 2 0 0 1 2 2v2"/></svg>
                        </button>
                    </div>
                </div>
                <h3 class="task-title">${task.title}</h3>
                <p class="task-desc">${task.description || 'No description provided.'}</p>
                <div class="task-meta">
                    <span class="badge badge-outline">${task.priority} Priority</span>
                    <small class="task-date">${new Date(task.created_date).toLocaleDateString()}</small>
                </div>
            </div>
        `).join('');
    }

    function updateAnalyticsUI(data) {
        totalTasksEl.innerText = data.total_tasks;
        completedTasksEl.innerText = data.completed_tasks;
        pendingTasksEl.innerText = data.pending_tasks;
        completionRateEl.innerText = `${data.completion_percentage}%`;
    }

    // --- Modal Logic ---

    function openModal(task = null) {
        document.getElementById('modalTitle').innerText = task ? 'Edit Task' : 'Add New Task';
        document.getElementById('taskId').value = task ? task.id : '';
        document.getElementById('taskTitle').value = task ? task.title : '';
        document.getElementById('taskDescription').value = task ? task.description : '';
        document.getElementById('taskPriority').value = task ? task.priority : 'medium';
        document.getElementById('taskStatus').value = task ? task.status : 'pending';
        
        taskModal.style.display = 'block';
    }

    function closeModal() {
        taskModal.style.display = 'none';
        taskForm.reset();
    }

    window.editTask = function(id) {
        const task = tasks.find(t => t.id === id);
        if (task) openModal(task);
    };

    // --- WebSockets ---

    function initWebSockets() {
        socket = io();

        socket.on('connect', () => {
            console.log('Connected to WebSocket server');
        });

        // Listen for real-time task updates
        socket.on('task_added', (data) => {
            showNotification('New Task', data.message, 'success');
            fetchTasks();
            fetchAnalytics();
        });

        socket.on('task_updated', (data) => {
            showNotification('Updated', data.message, 'success');
            fetchTasks();
            fetchAnalytics();
        });

        socket.on('task_deleted', (data) => {
            showNotification('Deleted', data.message, 'warning');
            fetchTasks();
            fetchAnalytics();
        });
    }

    // --- Notifications ---

    function showNotification(title, message, type = 'success') {
        const container = document.getElementById('notificationContainer');
        const notification = document.createElement('div');
        notification.className = `notification notify-${type}`;
        
        notification.innerHTML = `
            <div class="notify-icon">
                ${type === 'success' ? '✓' : type === 'error' ? '✕' : 'ℹ'}
            </div>
            <div class="notify-content">
                <strong>${title}</strong>
                <p>${message}</p>
            </div>
        `;

        container.appendChild(notification);

        // Remove after 4 seconds
        setTimeout(() => {
            notification.style.opacity = '0';
            notification.style.transform = 'translateX(20px)';
            setTimeout(() => notification.remove(), 400);
        }, 4000);
    }
});
