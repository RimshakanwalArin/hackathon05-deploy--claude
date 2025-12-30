// [T007-REDESIGN] Home Page with Smooth Animations
// Beautiful modern task management interface with SaaS dashboard design and fluid animations

import React, { useEffect, useState } from 'react';
import { motion } from 'framer-motion';
import { useTasks } from '@/hooks/useTasks';
import TaskList from '@/components/TaskList';
import TaskForm from '@/components/TaskForm';
import Modal from '@/components/Modal';
import ErrorAlert from '@/components/ErrorAlert';
import { Task, TaskStatus } from '@/types';
import { setReminder, clearReminder, requestNotificationPermission, initializeReminders, storeReminderTime, deleteReminderTime } from '@/services/reminderService';
import type { TaskFormData } from '@/components/TaskForm';

export default function Home() {
  const { tasks, loading, error, fetchTasks, createTask, updateTask, deleteTask, completeTask, clearError } =
    useTasks();
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [showEditModal, setShowEditModal] = useState(false);
  const [isCreating, setIsCreating] = useState(false);
  const [isUpdating, setIsUpdating] = useState(false);
  const [searchQuery, setSearchQuery] = useState('');
  const [editingTask, setEditingTask] = useState<Task | null>(null);

  // Load tasks on mount and initialize reminders
  useEffect(() => {
    fetchTasks();
    requestNotificationPermission();
    initializeReminders();
  }, []);

  // Filter tasks based on search query
  const filteredTasks = tasks.filter((task) => {
    const query = searchQuery.toLowerCase();
    return (
      task.title.toLowerCase().includes(query) ||
      (task.description && task.description.toLowerCase().includes(query))
    );
  });

  const handleCreateTask = async (formData: TaskFormData) => {
    setIsCreating(true);
    try {
      const { reminderTime, ...taskData } = formData;

      // Include reminder_time in task data
      const taskDataWithReminder = {
        ...taskData,
        reminder_time: reminderTime,
      };

      const result = await createTask(taskDataWithReminder);
      if (result) {
        // Store reminder time for display on task card
        if (reminderTime) {
          storeReminderTime(result.id, reminderTime);
          setReminder(result.id, result.title, reminderTime);
        }
        setShowCreateModal(false);
      }
    } finally {
      setIsCreating(false);
    }
  };

  const handleCompleteTask = async (task: Task) => {
    if (confirm(`Mark "${task.title}" as complete?`)) {
      await completeTask(task.id);
    }
  };

  const handleDeleteTask = async (task: Task) => {
    if (confirm(`Are you sure you want to delete "${task.title}"?`)) {
      // Clear reminder for this task
      clearReminder(task.id);
      deleteReminderTime(task.id);
      await deleteTask(task.id);
    }
  };

  const handleEditClick = (task: Task) => {
    setEditingTask(task);
    setShowEditModal(true);
  };

  const handleUpdateTask = async (formData: TaskFormData) => {
    if (!editingTask) return;

    setIsUpdating(true);
    try {
      const { reminderTime, ...taskData } = formData;

      // Include reminder_time in task data
      const taskDataWithReminder = {
        ...taskData,
        reminder_time: reminderTime,
      };

      const result = await updateTask(editingTask.id, taskDataWithReminder);
      if (result) {
        // Update reminder - clear old and set new if provided
        clearReminder(editingTask.id);
        deleteReminderTime(editingTask.id);

        if (reminderTime) {
          storeReminderTime(result.id, reminderTime);
          setReminder(result.id, result.title, reminderTime);
        }
        setShowEditModal(false);
        setEditingTask(null);
      }
    } finally {
      setIsUpdating(false);
    }
  };

  return (
    <div className="min-h-screen bg-gradient-to-br from-gray-50 via-white to-gray-50">
      {/* Sticky Header with animations */}
      <motion.header
        initial={{ y: -100 }}
        animate={{ y: 0 }}
        transition={{ duration: 0.5, ease: 'easeOut' }}
        className="sticky top-0 z-40 border-b border-gray-200 bg-white/80 backdrop-blur-md shadow-sm"
      >
        <div className="mx-auto max-w-7xl px-6 py-6">
          {/* Top row: Title */}
          <div className="flex items-center justify-between mb-4">
            {/* Title Section */}
            <motion.div
              initial={{ opacity: 0, x: -20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.1, duration: 0.4 }}
            >
              <motion.h1
                className="text-3xl font-bold text-gray-900"
                initial={{ scale: 0.9 }}
                animate={{ scale: 1 }}
                transition={{ delay: 0.2, type: 'spring', stiffness: 260, damping: 20 }}
              >
                ✓ Task Management
              </motion.h1>
              <motion.p
                className="mt-1 text-sm text-gray-500"
                initial={{ opacity: 0 }}
                animate={{ opacity: 1 }}
                transition={{ delay: 0.3, duration: 0.3 }}
              >
                Phase V Advanced Cloud Deployment
              </motion.p>
            </motion.div>

            {/* Action Buttons */}
            <motion.div
              className="flex items-center gap-3"
              initial={{ opacity: 0, x: 20 }}
              animate={{ opacity: 1, x: 0 }}
              transition={{ delay: 0.2, duration: 0.4 }}
            >
              <motion.button
                onClick={() => fetchTasks()}
                disabled={loading}
                whileHover={{ y: -2 }}
                whileTap={{ y: 0, scale: 0.98 }}
                className="
                  rounded-lg border-2 border-gray-300 bg-white px-5 py-2.5
                  font-semibold text-gray-700 transition-all duration-200
                  hover:border-gray-400 hover:bg-gray-50 disabled:opacity-60
                  disabled:cursor-not-allowed
                "
              >
                {loading ? '⟳ Refreshing...' : '⟳ Refresh'}
              </motion.button>

              <motion.button
                onClick={() => setShowCreateModal(true)}
                whileHover={{ y: -2, boxShadow: '0 12px 24px rgba(37, 99, 235, 0.2)' }}
                whileTap={{ y: 0, scale: 0.98 }}
                className="
                  rounded-lg bg-blue-600 px-5 py-2.5 font-semibold text-white
                  transition-all duration-200
                  hover:bg-blue-700
                "
              >
                + New Task
              </motion.button>
            </motion.div>
          </div>

          {/* Bottom row: Search bar */}
          <motion.div
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: 0.3, duration: 0.3 }}
            className="flex items-center gap-2"
          >
            <motion.div
              className="relative flex-1 max-w-md"
              whileFocus={{ scale: 1.02 }}
            >
              <svg
                className="absolute left-3 top-3 h-5 w-5 text-gray-400"
                fill="none"
                stroke="currentColor"
                viewBox="0 0 24 24"
              >
                <path
                  strokeLinecap="round"
                  strokeLinejoin="round"
                  strokeWidth={2}
                  d="M21 21l-6-6m2-5a7 7 0 11-14 0 7 7 0 0114 0z"
                />
              </svg>
              <motion.input
                type="text"
                placeholder="Search tasks by title or description..."
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                whileFocus={{ scale: 1.01 }}
                className="
                  w-full rounded-lg border-2 border-gray-200 bg-white pl-10 pr-4 py-2.5
                  text-sm text-gray-900 placeholder-gray-500 transition-all duration-200
                  focus:border-blue-500 focus:outline-none focus:ring-2 focus:ring-blue-100
                "
              />
              {searchQuery && (
                <motion.button
                  onClick={() => setSearchQuery('')}
                  whileHover={{ scale: 1.1 }}
                  whileTap={{ scale: 0.9 }}
                  className="absolute right-3 top-3 text-gray-400 hover:text-gray-600"
                  aria-label="Clear search"
                >
                  ✕
                </motion.button>
              )}
            </motion.div>
            {searchQuery && (
              <motion.span
                initial={{ opacity: 0, scale: 0.9 }}
                animate={{ opacity: 1, scale: 1 }}
                className="text-sm text-gray-600 whitespace-nowrap"
              >
                {filteredTasks.length} result{filteredTasks.length !== 1 ? 's' : ''}
              </motion.span>
            )}
          </motion.div>
        </div>
      </motion.header>

      {/* Main Content */}
      <main className="mx-auto max-w-7xl px-6 py-8">
        {/* Error Alert */}
        {error && (
          <motion.div
            className="mb-6"
            initial={{ opacity: 0, y: -20 }}
            animate={{ opacity: 1, y: 0 }}
            exit={{ opacity: 0, y: -20 }}
            transition={{ duration: 0.3 }}
          >
            <ErrorAlert
              message={error.message}
              onClose={clearError}
            />
          </motion.div>
        )}

        {/* Task List */}
        <TaskList
          tasks={filteredTasks}
          loading={loading}
          onCompleteClick={handleCompleteTask}
          onEditClick={handleEditClick}
          onDeleteClick={handleDeleteTask}
        />
      </main>

      {/* Create Task Modal */}
      <Modal
        isOpen={showCreateModal}
        onClose={() => setShowCreateModal(false)}
        title="Create New Task"
        size="lg"
      >
        <TaskForm
          onSubmit={handleCreateTask}
          onCancel={() => setShowCreateModal(false)}
          loading={isCreating}
        />
      </Modal>

      {/* Edit Task Modal */}
      <Modal
        isOpen={showEditModal}
        onClose={() => {
          setShowEditModal(false);
          setEditingTask(null);
        }}
        title={`Edit: ${editingTask?.title || 'Task'}`}
        size="lg"
      >
        {editingTask && (
          <TaskForm
            onSubmit={handleUpdateTask}
            onCancel={() => {
              setShowEditModal(false);
              setEditingTask(null);
            }}
            loading={isUpdating}
            initialData={{
              title: editingTask.title,
              description: editingTask.description || '',
              due_date: editingTask.due_date,
              priority: editingTask.priority,
              reminder_time: editingTask.reminder_time,
            }}
            isEditing={true}
          />
        )}
      </Modal>
    </div>
  );
}
