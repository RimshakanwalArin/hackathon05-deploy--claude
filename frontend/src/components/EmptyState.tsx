// [T007-REDESIGN] EmptyState Component - Beautiful empty state with smooth animations

'use client';

import React from 'react';
import { motion } from 'framer-motion';

const EmptyState: React.FC = () => {
  return (
    <motion.div
      initial={{ opacity: 0, y: 20 }}
      animate={{ opacity: 1, y: 0 }}
      transition={{ duration: 0.4, ease: 'easeOut' }}
      className="flex flex-col items-center justify-center rounded-xl border-2 border-dashed border-gray-300 bg-gray-50 px-6 py-16"
    >
      {/* Icon with floating animation */}
      <motion.div
        className="mb-4 text-6xl"
        animate={{ y: [0, -10, 0] }}
        transition={{ duration: 3, repeat: Infinity, ease: 'easeInOut' }}
      >
        📋
      </motion.div>

      {/* Heading */}
      <motion.h3
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.1, duration: 0.3 }}
        className="mb-2 text-xl font-bold text-gray-900"
      >
        No tasks yet
      </motion.h3>

      {/* Description */}
      <motion.p
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.2, duration: 0.3 }}
        className="mb-6 max-w-sm text-center text-gray-600"
      >
        Get started by creating your first task. It's a great way to organize your work and stay productive.
      </motion.p>

      {/* Hint */}
      <motion.p
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ delay: 0.3, duration: 0.3 }}
        className="text-sm text-gray-500"
      >
        Click the <span className="font-semibold">"+ New Task"</span> button above to begin.
      </motion.p>
    </motion.div>
  );
};

export default EmptyState;
