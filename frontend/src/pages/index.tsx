// [T007] Home Page
// Main task management interface

import React, { useEffect, useState } from 'react';
import { useTasks } from '@/hooks/useTasks';
import TaskList from '@/components/TaskList';
import { Task, TaskCreateRequest, TaskStatus } from '@/types';

export default function Home() {
  const { tasks, loading, error, fetchTasks, createTask, updateTask, deleteTask, completeTask, clearError } =
    useTasks();
  const [showForm, setShowForm] = useState(false);
  const [formData, setFormData] = useState<TaskCreateRequest>({
    title: '',
    description: '',
    priority: 'Medium',
  });

  // Load tasks on mount
  useEffect(() => {
    fetchTasks();
  }, []);

  const handleCreateTask = async (e: React.FormEvent) => {
    e.preventDefault();

    if (!formData.title.trim()) {
      alert('Please enter a task title');
      return;
    }

    const result = await createTask(formData);
    if (result) {
      setFormData({ title: '', description: '', priority: 'Medium' });
      setShowForm(false);
    }
  };

  const handleCompleteTask = async (task: Task) => {
    if (confirm(`Mark "${task.title}" as complete?`)) {
      await completeTask(task.id);
    }
  };

  const handleDeleteTask = async (task: Task) => {
    if (confirm(`Are you sure you want to delete "${task.title}"?`)) {
      await deleteTask(task.id);
    }
  };

  return (
    <div className="container">
      <header className="header">
        <h1>Task Management</h1>
        <p>Phase V Advanced Cloud Deployment</p>
      </header>

      <main className="main">
        {error && (
          <div className="error-banner">
            <p>
              <strong>Error:</strong> {error.message}
            </p>
            <button className="btn-close" onClick={clearError}>
              ✕
            </button>
          </div>
        )}

        <div className="actions">
          <button
            className="btn btn-primary"
            onClick={() => setShowForm(!showForm)}
          >
            {showForm ? 'Cancel' : 'New Task'}
          </button>
          <button
            className="btn btn-secondary"
            onClick={() => fetchTasks()}
            disabled={loading}
          >
            {loading ? 'Refreshing...' : 'Refresh'}
          </button>
        </div>

        {showForm && (
          <form className="task-form" onSubmit={handleCreateTask}>
            <div className="form-group">
              <label htmlFor="title">Task Title *</label>
              <input
                id="title"
                type="text"
                placeholder="Enter task title"
                value={formData.title}
                onChange={(e) => setFormData({ ...formData, title: e.target.value })}
                required
              />
            </div>

            <div className="form-group">
              <label htmlFor="description">Description</label>
              <textarea
                id="description"
                placeholder="Enter task description (optional)"
                value={formData.description || ''}
                onChange={(e) => setFormData({ ...formData, description: e.target.value })}
                rows={4}
              />
            </div>

            <div className="form-row">
              <div className="form-group">
                <label htmlFor="priority">Priority</label>
                <select
                  id="priority"
                  value={formData.priority || 'Medium'}
                  onChange={(e) => setFormData({ ...formData, priority: e.target.value as any })}
                >
                  <option value="Low">Low</option>
                  <option value="Medium">Medium</option>
                  <option value="High">High</option>
                </select>
              </div>

              <div className="form-group">
                <label htmlFor="dueDate">Due Date</label>
                <input
                  id="dueDate"
                  type="date"
                  value={formData.due_date ? formData.due_date.split('T')[0] : ''}
                  onChange={(e) =>
                    setFormData({
                      ...formData,
                      due_date: e.target.value ? new Date(e.target.value).toISOString() : undefined,
                    })
                  }
                />
              </div>
            </div>

            <div className="form-actions">
              <button type="submit" className="btn btn-primary">
                Create Task
              </button>
              <button type="button" className="btn" onClick={() => setShowForm(false)}>
                Cancel
              </button>
            </div>
          </form>
        )}

        <TaskList
          tasks={tasks}
          loading={loading}
          onCompleteClick={handleCompleteTask}
          onDeleteClick={handleDeleteTask}
        />
      </main>

      <style jsx>{`
        .container {
          max-width: 1200px;
          margin: 0 auto;
          padding: 2rem;
          font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
        }

        .header {
          text-align: center;
          margin-bottom: 2rem;
          border-bottom: 2px solid #f0f0f0;
          padding-bottom: 1rem;
        }

        .header h1 {
          margin: 0;
          font-size: 2.5rem;
          color: #333;
        }

        .header p {
          margin: 0.5rem 0 0 0;
          color: #666;
          font-size: 0.95rem;
        }

        .main {
          width: 100%;
        }

        .error-banner {
          padding: 1rem;
          margin-bottom: 1.5rem;
          background-color: #ffebee;
          border: 1px solid #ef5350;
          border-radius: 4px;
          display: flex;
          justify-content: space-between;
          align-items: center;
          color: #c62828;
        }

        .error-banner p {
          margin: 0;
        }

        .btn-close {
          background: none;
          border: none;
          color: #c62828;
          cursor: pointer;
          font-size: 1.25rem;
        }

        .actions {
          display: flex;
          gap: 1rem;
          margin-bottom: 2rem;
        }

        .btn {
          padding: 0.75rem 1.5rem;
          border: 1px solid #ddd;
          border-radius: 4px;
          background-color: #fff;
          color: #333;
          cursor: pointer;
          font-size: 1rem;
          transition: all 0.2s ease;
        }

        .btn:hover:not(:disabled) {
          background-color: #f5f5f5;
        }

        .btn:disabled {
          opacity: 0.6;
          cursor: not-allowed;
        }

        .btn-primary {
          background-color: #1976d2;
          color: #fff;
          border-color: #1976d2;
        }

        .btn-primary:hover {
          background-color: #1565c0;
        }

        .btn-secondary {
          background-color: #f5f5f5;
          color: #333;
        }

        .task-form {
          padding: 1.5rem;
          margin-bottom: 2rem;
          border: 1px solid #ddd;
          border-radius: 4px;
          background-color: #fafafa;
        }

        .form-group {
          margin-bottom: 1rem;
        }

        .form-group label {
          display: block;
          margin-bottom: 0.5rem;
          color: #333;
          font-weight: 500;
        }

        .form-group input,
        .form-group textarea,
        .form-group select {
          width: 100%;
          padding: 0.75rem;
          border: 1px solid #ddd;
          border-radius: 4px;
          font-size: 1rem;
          font-family: inherit;
        }

        .form-group input:focus,
        .form-group textarea:focus,
        .form-group select:focus {
          outline: none;
          border-color: #1976d2;
          box-shadow: 0 0 0 3px rgba(25, 118, 210, 0.1);
        }

        .form-row {
          display: grid;
          grid-template-columns: 1fr 1fr;
          gap: 1rem;
        }

        .form-actions {
          display: flex;
          gap: 1rem;
          margin-top: 1.5rem;
        }

        @media (max-width: 768px) {
          .container {
            padding: 1rem;
          }

          .header h1 {
            font-size: 1.75rem;
          }

          .form-row {
            grid-template-columns: 1fr;
          }

          .actions {
            flex-direction: column;
          }
        }
      `}</style>
    </div>
  );
}
