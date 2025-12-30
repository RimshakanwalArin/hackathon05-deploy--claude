// [T007-REDESIGN] TaskList Component - Modern Grid Layout with Cards and Animations
// Beautiful modern task list with stagger animations and smooth transitions

'use client';

import React from 'react';
import { motion } from 'framer-motion';
import { Task } from '@/types';
import TaskCard from './TaskCard';
import EmptyState from './EmptyState';
import LoadingState from './LoadingState';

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
  onEditClick,
  onDeleteClick,
  onCompleteClick,
}) => {
  if (loading) {
    return <LoadingState />;
  }

  if (!tasks || tasks.length === 0) {
    return <EmptyState />;
  }

  const containerVariants = {
    hidden: { opacity: 0 },
    visible: {
      opacity: 1,
      transition: {
        staggerChildren: 0.08,
        delayChildren: 0.1,
      },
    },
  };

  const headerVariants = {
    hidden: { opacity: 0, y: -20 },
    visible: {
      opacity: 1,
      y: 0,
      transition: { duration: 0.4, ease: 'easeOut' },
    },
  };

  return (
    <motion.div
      className="w-full space-y-6"
      initial="hidden"
      animate="visible"
      variants={containerVariants}
    >
      {/* Header with task count - Animated entrance */}
      <motion.div
        className="flex items-center justify-between"
        variants={headerVariants}
      >
        <h2 className="text-2xl font-bold text-gray-900">
          Your Tasks
          <motion.span
            initial={{ scale: 0 }}
            animate={{ scale: 1 }}
            transition={{ delay: 0.3, type: 'spring', stiffness: 260, damping: 20 }}
            className="ml-2 inline-block rounded-full bg-blue-100 px-3 py-1 text-sm font-semibold text-blue-700"
          >
            {tasks.length}
          </motion.span>
        </h2>
      </motion.div>

      {/* Task Grid - Responsive layout with stagger animation */}
      <motion.div
        className="grid gap-4 grid-cols-1 md:grid-cols-2 lg:grid-cols-3"
        variants={containerVariants}
      >
        {tasks.map((task) => (
          <TaskCard
            key={task.id}
            task={task}
            onCompleteClick={onCompleteClick}
            onEditClick={onEditClick}
            onDeleteClick={onDeleteClick}
          />
        ))}
      </motion.div>
    </motion.div>
  );
};

export default TaskList;
