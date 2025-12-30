// [T007-REDESIGN] ErrorAlert Component - Modern error notification with animations

'use client';

import React from 'react';
import { motion } from 'framer-motion';

interface ErrorAlertProps {
  message: string;
  onClose?: () => void;
}

const ErrorAlert: React.FC<ErrorAlertProps> = ({ message, onClose }) => {
  return (
    <motion.div
      initial={{ opacity: 0, y: -20, x: -20 }}
      animate={{ opacity: 1, y: 0, x: 0 }}
      exit={{ opacity: 0, y: -20, x: -20 }}
      transition={{ duration: 0.3, type: 'spring', stiffness: 260, damping: 20 }}
      className="flex items-center justify-between rounded-lg border-l-4 border-red-500 bg-red-50 px-5 py-4 shadow-sm"
    >
      {/* Icon and message */}
      <div className="flex items-center gap-3">
        <div className="text-xl">⚠️</div>
        <div>
          <p className="text-sm font-semibold text-red-900">Error</p>
          <p className="text-sm text-red-800">{message}</p>
        </div>
      </div>

      {/* Close button */}
      {onClose && (
        <motion.button
          onClick={onClose}
          whileHover={{ scale: 1.15 }}
          whileTap={{ scale: 0.9 }}
          className="ml-4 text-red-600 hover:text-red-900 transition-colors duration-150"
          aria-label="Close alert"
        >
          ✕
        </motion.button>
      )}
    </motion.div>
  );
};

export default ErrorAlert;
