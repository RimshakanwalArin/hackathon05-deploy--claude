// [T007-REDESIGN] LoadingState Component - Elegant loading skeleton

'use client';

import React from 'react';

const LoadingState: React.FC = () => {
  return (
    <div className="w-full space-y-6">
      {/* Header skeleton */}
      <div className="flex items-center justify-between">
        <div className="h-8 w-48 animate-pulse rounded bg-gray-200" />
      </div>

      {/* Grid of skeleton cards */}
      <div className="grid gap-4 grid-cols-1 md:grid-cols-2 lg:grid-cols-3">
        {Array.from({ length: 6 }).map((_, i) => (
          <div
            key={i}
            className="space-y-3 rounded-lg border-2 border-gray-200 bg-white p-5"
          >
            {/* Title skeleton */}
            <div className="h-6 w-3/4 animate-pulse rounded bg-gray-200" />

            {/* Description skeleton */}
            <div className="space-y-2">
              <div className="h-4 w-full animate-pulse rounded bg-gray-100" />
              <div className="h-4 w-5/6 animate-pulse rounded bg-gray-100" />
            </div>

            {/* Badges skeleton */}
            <div className="flex gap-2">
              <div className="h-6 w-20 animate-pulse rounded-full bg-gray-100" />
              <div className="h-6 w-20 animate-pulse rounded-full bg-gray-100" />
            </div>

            {/* Meta skeleton */}
            <div className="border-t border-gray-100 pt-3">
              <div className="h-3 w-32 animate-pulse rounded bg-gray-100" />
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default LoadingState;
