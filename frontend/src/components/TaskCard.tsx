// [T007-REDESIGN] TaskCard Component - Modern SaaS Card Layout with Animations
// Beautiful individual task card with smooth animations, hover effects, and transitions

'use client';

import React, { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { Task, TaskStatus, TaskPriority } from '@/types';
import { getReminderTime } from '@/services/reminderService';

interface TaskCardProps {
  task: Task;
  onCompleteClick?: (task: Task) => void;
  onEditClick?: (task: Task) => void;
  onDeleteClick?: (task: Task) => void;
}

const TaskCard: React.FC<TaskCardProps> = ({
  task,
  onCompleteClick,
  onEditClick,
  onDeleteClick,
}) => {
  const [reminderTime, setReminderTime] = useState<string | null>(null);

  // Get reminder time from localStorage on mount
  useEffect(() => {
    const time = getReminderTime(task.id);
    setReminderTime(time);
  }, [task.id]);

  const isCompleted = task.status === TaskStatus.Complete;
  const isArchived = task.status === TaskStatus.Archived;

  const getPriorityStyles = (priority: TaskPriority) => {
    switch (priority) {
      case TaskPriority.High:
        return 'bg-red-100 text-red-800 border-red-200';
      case TaskPriority.Medium:
        return 'bg-amber-100 text-amber-800 border-amber-200';
      case TaskPriority.Low:
        return 'bg-green-100 text-green-800 border-green-200';
      default:
        return 'bg-gray-100 text-gray-800 border-gray-200';
    }
  };

  const getStatusStyles = (status: TaskStatus) => {
    switch (status) {
      case TaskStatus.New:
        return 'bg-blue-100 text-blue-800 border-blue-200';
      case TaskStatus.InProgress:
        return 'bg-amber-100 text-amber-800 border-amber-200';
      case TaskStatus.Complete:
        return 'bg-green-100 text-green-800 border-green-200';
      case TaskStatus.Archived:
        return 'bg-gray-100 text-gray-800 border-gray-200';
      default:
        return 'bg-gray-100 text-gray-800 border-gray-200';
    }
  };

  const getStatusLabel = (status: TaskStatus) => {
    const labels: Record<TaskStatus, string> = {
      [TaskStatus.New]: 'New',
      [TaskStatus.InProgress]: 'In Progress',
      [TaskStatus.Complete]: 'Completed',
      [TaskStatus.Archived]: 'Archived',
    };
    return labels[status] || status;
  };

  const getPriorityLabel = (priority: TaskPriority) => {
    const labels: Record<TaskPriority, string> = {
      [TaskPriority.High]: 'High',
      [TaskPriority.Medium]: 'Medium',
      [TaskPriority.Low]: 'Low',
    };
    return labels[priority] || priority;
  };

  const formatDate = (dateString: string) => {
    const date = new Date(dateString);
    return date.toLocaleDateString('en-US', {
      month: 'short',
      day: 'numeric',
      year: 'numeric',
    });
  };

  return (
    <motion.div
      layout
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      exit={{ opacity: 0, y: -20 }}
      transition={{
        type: 'spring',
        stiffness: 260,
        damping: 20,
        duration: 0.3,
      }}
      whileHover={{
        y: -4,
        boxShadow: '0 12px 24px rgba(37, 99, 235, 0.15)',
      }}
      className={`
        group relative flex flex-col gap-3 rounded-lg border-2 border-gray-200
        bg-white p-5 transition-all duration-200 cursor-pointer
        ${
          isCompleted
            ? 'bg-gray-50 opacity-60'
            : 'hover:border-blue-300'
        }
        ${isArchived ? 'bg-gray-50 opacity-50' : ''}
      `}
    >
      {/* Top Section: Title & Actions */}
      <div className="flex items-start justify-between gap-3">
        <div className="flex-1 min-w-0">
          {/* Task Title */}
          <h3
            className={`
              text-base font-bold leading-tight break-words
              ${
                isCompleted
                  ? 'line-through text-gray-500'
                  : 'text-gray-900'
              }
            `}
          >
            {task.title}
          </h3>
        </div>

        {/* Action Buttons - Right Aligned with animations */}
        <motion.div
          className="flex items-center gap-2 opacity-0 transition-opacity duration-200 group-hover:opacity-100"
          initial={{ x: 10, opacity: 0 }}
          whileHover={{ x: 0 }}
          animate={{ opacity: 0 }}
          whileInView={{ opacity: 1 }}
        >
          {!isCompleted && !isArchived && (
            <motion.button
              onClick={() => onCompleteClick?.(task)}
              whileHover={{ scale: 1.1 }}
              whileTap={{ scale: 0.95 }}
              className="flex h-8 w-8 items-center justify-center rounded bg-green-100 text-green-700 hover:bg-green-200 transition-colors duration-150"
              title="Mark as complete"
              aria-label="Mark as complete"
            >
              <span className="text-sm">✓</span>
            </motion.button>
          )}

          {!isArchived && (
            <motion.button
              onClick={() => onEditClick?.(task)}
              whileHover={{ scale: 1.1 }}
              whileTap={{ scale: 0.95 }}
              className="flex h-8 w-8 items-center justify-center rounded bg-blue-100 text-blue-700 hover:bg-blue-200 transition-colors duration-150"
              title="Edit task"
              aria-label="Edit task"
            >
              <span className="text-sm">✎</span>
            </motion.button>
          )}

          <motion.button
            onClick={() => onDeleteClick?.(task)}
            whileHover={{ scale: 1.1 }}
            whileTap={{ scale: 0.95 }}
            className="flex h-8 w-8 items-center justify-center rounded bg-red-100 text-red-700 hover:bg-red-200 transition-colors duration-150"
            title="Delete task"
            aria-label="Delete task"
          >
            <span className="text-sm">✕</span>
          </motion.button>
        </motion.div>
      </div>

      {/* Description */}
      {task.description && (
        <p className="text-sm text-gray-600 line-clamp-2">
          {task.description}
        </p>
      )}

      {/* Middle Section: Badges */}
      <div className="flex flex-wrap items-center gap-2">
        {/* Priority Badge */}
        <span
          className={`
            inline-flex items-center rounded-full border px-3 py-1
            text-xs font-semibold uppercase
            ${getPriorityStyles(task.priority)}
          `}
        >
          {getPriorityLabel(task.priority)}
        </span>

        {/* Status Badge */}
        <span
          className={`
            inline-flex items-center rounded-full border px-3 py-1
            text-xs font-semibold uppercase
            ${getStatusStyles(task.status)}
          `}
        >
          {getStatusLabel(task.status)}
        </span>
      </div>

      {/* Bottom Section: Meta Information */}
      <div className="flex flex-wrap items-center gap-3 text-xs text-gray-500 border-t border-gray-100 pt-3">
        {task.due_date && (
          <div className="flex items-center gap-1">
            <span className="text-gray-400">📅</span>
            <span>Due: {formatDate(task.due_date)}</span>
          </div>
        )}

        {reminderTime && (
          <div className="flex items-center gap-1">
            <span className="text-blue-400">⏰</span>
            <span className="text-blue-600 font-semibold">Alarm: {reminderTime}</span>
          </div>
        )}

        <div className="flex items-center gap-1">
          <span className="text-gray-400">📝</span>
          <span>Created: {formatDate(task.created_at)}</span>
        </div>
      </div>
    </motion.div>
  );
};

export default TaskCard;
