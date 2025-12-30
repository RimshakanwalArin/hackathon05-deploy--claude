// [T007-REDESIGN] TaskForm Component - Beautiful form with smooth input animations

'use client';

import React, { useState } from 'react';
import { motion } from 'framer-motion';
import { TaskCreateRequest, TaskPriority } from '@/types';

export interface TaskFormData extends TaskCreateRequest {
  reminderTime?: string; // HH:MM format
}

interface TaskFormProps {
  onSubmit: (data: TaskFormData) => Promise<void>;
  onCancel?: () => void;
  loading?: boolean;
  initialData?: TaskCreateRequest;
  isEditing?: boolean;
}

const TaskForm: React.FC<TaskFormProps> = ({
  onSubmit,
  onCancel,
  loading = false,
  initialData,
  isEditing = false,
}) => {
  const [formData, setFormData] = useState<TaskFormData>(
    initialData || {
      title: '',
      description: '',
      priority: TaskPriority.Medium,
    }
  );

  const [reminderTime, setReminderTime] = useState<string>(
    (initialData as TaskFormData)?.reminderTime || ''
  );
  const [errors, setErrors] = useState<Record<string, string>>({});

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();

    // Validation
    const newErrors: Record<string, string> = {};
    if (!formData.title.trim()) {
      newErrors.title = 'Task title is required';
    }

    if (Object.keys(newErrors).length > 0) {
      setErrors(newErrors);
      return;
    }

    try {
      const submitData: TaskFormData = {
        ...formData,
        reminderTime: reminderTime || undefined,
      };
      await onSubmit(submitData);
      // Only reset form if creating new task, not editing
      if (!isEditing) {
        setFormData({ title: '', description: '', priority: TaskPriority.Medium });
        setReminderTime('');
      }
      setErrors({});
    } catch (error) {
      // Error handled by parent
    }
  };

  const containerVariants = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: {
        staggerChildren: 0.1,
        delayChildren: 0.1,
      },
    },
  };

  const itemVariants = {
    hidden: { opacity: 0, y: 10 },
    visible: {
      opacity: 1,
      y: 0,
      transition: { duration: 0.3, ease: 'easeOut' },
    },
  };

  return (
    <motion.form
      onSubmit={handleSubmit}
      className="space-y-5"
      variants={containerVariants}
      initial="hidden"
      animate="visible"
    >
      {/* Title Input */}
      <motion.div variants={itemVariants}>
        <label htmlFor="title" className="block text-sm font-semibold text-gray-900 mb-2">
          Task Title <span className="text-red-500">*</span>
        </label>
        <motion.input
          whileFocus={{ scale: 1.01 }}
          id="title"
          type="text"
          placeholder="Enter task title"
          value={formData.title}
          onChange={(e) => {
            setFormData({ ...formData, title: e.target.value });
            if (errors.title) setErrors({ ...errors, title: '' });
          }}
          className={`
            w-full rounded-lg border-2 bg-white px-4 py-2.5 text-gray-900
            placeholder-gray-500 transition-colors duration-200
            focus:border-blue-500 focus:outline-none
            ${errors.title ? 'border-red-500' : 'border-gray-200'}
          `}
        />
        {errors.title && (
          <motion.p
            initial={{ opacity: 0, y: -5 }}
            animate={{ opacity: 1, y: 0 }}
            className="mt-1 text-sm text-red-600"
          >
            {errors.title}
          </motion.p>
        )}
      </motion.div>

      {/* Description Input */}
      <motion.div variants={itemVariants}>
        <label htmlFor="description" className="block text-sm font-semibold text-gray-900 mb-2">
          Description <span className="text-xs text-gray-500 font-normal">(Optional)</span>
        </label>
        <motion.textarea
          whileFocus={{ scale: 1.01 }}
          id="description"
          placeholder="Add a description for your task..."
          value={formData.description || ''}
          onChange={(e) => setFormData({ ...formData, description: e.target.value })}
          rows={4}
          className="
            w-full rounded-lg border-2 border-gray-200 bg-white px-4 py-2.5
            text-gray-900 placeholder-gray-500 transition-colors duration-200
            focus:border-blue-500 focus:outline-none resize-none
          "
        />
      </motion.div>

      {/* Priority & Due Date & Reminder */}
      <motion.div className="grid grid-cols-3 gap-4" variants={itemVariants}>
        {/* Priority */}
        <div>
          <label htmlFor="priority" className="block text-sm font-semibold text-gray-900 mb-2">
            Priority
          </label>
          <motion.select
            whileFocus={{ scale: 1.01 }}
            id="priority"
            value={formData.priority || TaskPriority.Medium}
            onChange={(e) => setFormData({ ...formData, priority: e.target.value as TaskPriority })}
            className="
              w-full rounded-lg border-2 border-gray-200 bg-white px-4 py-2.5
              text-gray-900 transition-colors duration-200
              focus:border-blue-500 focus:outline-none
            "
          >
            <option value={TaskPriority.Low}>Low</option>
            <option value={TaskPriority.Medium}>Medium</option>
            <option value={TaskPriority.High}>High</option>
          </motion.select>
        </div>

        {/* Due Date */}
        <div>
          <label htmlFor="dueDate" className="block text-sm font-semibold text-gray-900 mb-2">
            Due Date <span className="text-xs text-gray-500 font-normal">(Optional)</span>
          </label>
          <motion.input
            whileFocus={{ scale: 1.01 }}
            id="dueDate"
            type="date"
            value={formData.due_date ? formData.due_date.split('T')[0] : ''}
            onChange={(e) =>
              setFormData({
                ...formData,
                due_date: e.target.value ? new Date(e.target.value).toISOString() : undefined,
              })
            }
            className="
              w-full rounded-lg border-2 border-gray-200 bg-white px-4 py-2.5
              text-gray-900 transition-colors duration-200
              focus:border-blue-500 focus:outline-none
            "
          />
        </div>

        {/* Reminder */}
        <div>
          <label htmlFor="reminder" className="block text-sm font-semibold text-gray-900 mb-2">
            ⏰ Reminder <span className="text-xs text-gray-500 font-normal">(Time)</span>
          </label>
          <motion.input
            whileFocus={{ scale: 1.01 }}
            id="reminder"
            type="time"
            value={reminderTime}
            onChange={(e) => setReminderTime(e.target.value)}
            className="
              w-full rounded-lg border-2 border-gray-200 bg-white px-4 py-2.5
              text-gray-900 transition-colors duration-200
              focus:border-blue-500 focus:outline-none
            "
          />
          <p className="text-xs text-gray-500 mt-1">
            {reminderTime && `Alert at ${reminderTime}`}
          </p>
        </div>
      </motion.div>

      {/* Form Actions */}
      <motion.div className="flex gap-3 border-t border-gray-200 pt-5" variants={itemVariants}>
        <motion.button
          type="submit"
          disabled={loading}
          whileHover={{ y: -2 }}
          whileTap={{ y: 0, scale: 0.98 }}
          className="
            flex-1 rounded-lg bg-blue-600 px-4 py-2.5 font-semibold text-white
            transition-all duration-200
            hover:bg-blue-700 disabled:opacity-60 disabled:cursor-not-allowed
          "
        >
          {loading ? (isEditing ? 'Updating...' : 'Creating...') : isEditing ? 'Update Task' : 'Create Task'}
        </motion.button>
        {onCancel && (
          <motion.button
            type="button"
            onClick={onCancel}
            whileHover={{ y: -2 }}
            whileTap={{ y: 0, scale: 0.98 }}
            className="
              flex-1 rounded-lg border-2 border-gray-300 bg-white px-4 py-2.5
              font-semibold text-gray-700 transition-colors duration-200
              hover:bg-gray-50
            "
          >
            Cancel
          </motion.button>
        )}
      </motion.div>
    </motion.form>
  );
};

export default TaskForm;
