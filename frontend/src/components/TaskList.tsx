// [T007] TaskList Component
// Display tasks in a list format with actions

'use client';

import React from 'react';
import { Task, TaskStatus, TaskPriority } from '@/types';

interface TaskListProps {
  tasks: Task[];
  loading?: boolean;
  onTaskClick?: (task: Task) => void;
  onEditClick?: (task: Task) => void;
  onDeleteClick?: (task: Task) => void;
  onCompleteClick?: (task: Task) => void;
}

const TaskList: React.FC<TaskListProps> = ({
  tasks,
  loading = false,
  onTaskClick,
  onEditClick,
  onDeleteClick,
  onCompleteClick,
}) => {
  if (loading) {
    return (
      <div className="task-list-loading">
        <p>Loading tasks...</p>
      </div>
    );
  }

  if (!tasks || tasks.length === 0) {
    return (
      <div className="task-list-empty">
        <p>No tasks found. Create one to get started!</p>
      </div>
    );
  }

  const getPriorityColor = (priority: TaskPriority) => {
    switch (priority) {
      case TaskPriority.High:
        return 'priority-high';
      case TaskPriority.Medium:
        return 'priority-medium';
      case TaskPriority.Low:
        return 'priority-low';
      default:
        return '';
    }
  };

  const getStatusBadge = (status: TaskStatus) => {
    switch (status) {
      case TaskStatus.New:
        return 'status-new';
      case TaskStatus.InProgress:
        return 'status-in-progress';
      case TaskStatus.Complete:
        return 'status-complete';
      case TaskStatus.Archived:
        return 'status-archived';
      default:
        return '';
    }
  };

  return (
    <div className="task-list">
      <div className="task-list-header">
        <h2>Tasks ({tasks.length})</h2>
      </div>

      <ul className="task-list-items">
        {tasks.map((task) => (
          <li
            key={task.id}
            className={`task-item ${task.status === TaskStatus.Complete ? 'completed' : ''}`}
          >
            <div className="task-item-content" onClick={() => onTaskClick?.(task)}>
              <div className="task-item-header">
                <h3 className="task-title">{task.title}</h3>
                <div className="task-badges">
                  <span className={`priority-badge ${getPriorityColor(task.priority)}`}>
                    {task.priority}
                  </span>
                  <span className={`status-badge ${getStatusBadge(task.status)}`}>
                    {task.status}
                  </span>
                </div>
              </div>

              {task.description && (
                <p className="task-description">{task.description}</p>
              )}

              <div className="task-meta">
                {task.due_date && (
                  <span className="task-due-date">
                    Due: {new Date(task.due_date).toLocaleDateString()}
                  </span>
                )}
                <span className="task-created">
                  Created: {new Date(task.created_at).toLocaleDateString()}
                </span>
              </div>
            </div>

            <div className="task-actions">
              {task.status !== TaskStatus.Complete && (
                <button
                  className="btn btn-complete"
                  onClick={() => onCompleteClick?.(task)}
                  title="Mark as complete"
                >
                  ✓
                </button>
              )}
              <button
                className="btn btn-edit"
                onClick={() => onEditClick?.(task)}
                title="Edit task"
              >
                ✎
              </button>
              <button
                className="btn btn-delete"
                onClick={() => onDeleteClick?.(task)}
                title="Delete task"
              >
                ✕
              </button>
            </div>
          </li>
        ))}
      </ul>

      <style jsx>{`
        .task-list {
          width: 100%;
        }

        .task-list-header {
          margin-bottom: 1.5rem;
        }

        .task-list-header h2 {
          margin: 0;
          font-size: 1.5rem;
          color: #333;
        }

        .task-list-loading,
        .task-list-empty {
          padding: 2rem;
          text-align: center;
          color: #666;
          border: 1px solid #eee;
          border-radius: 4px;
        }

        .task-list-items {
          list-style: none;
          padding: 0;
          margin: 0;
          display: flex;
          flex-direction: column;
          gap: 0.5rem;
        }

        .task-item {
          display: flex;
          justify-content: space-between;
          align-items: center;
          padding: 1rem;
          border: 1px solid #ddd;
          border-radius: 4px;
          background-color: #fff;
          transition: all 0.2s ease;
        }

        .task-item:hover {
          box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
        }

        .task-item.completed {
          opacity: 0.6;
          background-color: #f5f5f5;
        }

        .task-item-content {
          flex: 1;
          cursor: pointer;
        }

        .task-item-header {
          display: flex;
          justify-content: space-between;
          align-items: center;
          margin-bottom: 0.5rem;
        }

        .task-title {
          margin: 0;
          font-size: 1.1rem;
          color: #333;
          flex: 1;
        }

        .task-item.completed .task-title {
          text-decoration: line-through;
          color: #999;
        }

        .task-badges {
          display: flex;
          gap: 0.5rem;
        }

        .priority-badge,
        .status-badge {
          display: inline-block;
          padding: 0.25rem 0.75rem;
          border-radius: 3px;
          font-size: 0.75rem;
          font-weight: 600;
          text-transform: uppercase;
        }

        .priority-badge {
          background-color: #f0f0f0;
          color: #333;
        }

        .priority-high {
          background-color: #ffebee;
          color: #c62828;
        }

        .priority-medium {
          background-color: #fff3e0;
          color: #e65100;
        }

        .priority-low {
          background-color: #e8f5e9;
          color: #2e7d32;
        }

        .status-badge {
          background-color: #e3f2fd;
          color: #1565c0;
        }

        .status-new {
          background-color: #e3f2fd;
          color: #1565c0;
        }

        .status-in-progress {
          background-color: #fff3e0;
          color: #e65100;
        }

        .status-complete {
          background-color: #e8f5e9;
          color: #2e7d32;
        }

        .status-archived {
          background-color: #f5f5f5;
          color: #666;
        }

        .task-description {
          margin: 0.5rem 0;
          color: #666;
          font-size: 0.9rem;
        }

        .task-meta {
          display: flex;
          gap: 1rem;
          font-size: 0.75rem;
          color: #999;
        }

        .task-actions {
          display: flex;
          gap: 0.5rem;
          margin-left: 1rem;
        }

        .btn {
          padding: 0.5rem 0.75rem;
          border: none;
          border-radius: 3px;
          background-color: #f0f0f0;
          color: #333;
          cursor: pointer;
          font-size: 0.9rem;
          transition: all 0.2s ease;
        }

        .btn:hover {
          background-color: #e0e0e0;
        }

        .btn-complete {
          background-color: #e8f5e9;
          color: #2e7d32;
        }

        .btn-complete:hover {
          background-color: #c8e6c9;
        }

        .btn-edit {
          background-color: #e3f2fd;
          color: #1565c0;
        }

        .btn-edit:hover {
          background-color: #bbdefb;
        }

        .btn-delete {
          background-color: #ffebee;
          color: #c62828;
        }

        .btn-delete:hover {
          background-color: #ffcdd2;
        }
      `}</style>
    </div>
  );
};

export default TaskList;
