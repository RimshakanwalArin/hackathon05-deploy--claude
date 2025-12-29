// [T025] useDebounce Hook
// Custom hook for debouncing values

import { useState, useEffect } from 'react';

/**
 * Hook for debouncing values
 * @param value - the value to debounce
 * @param delay - debounce delay in milliseconds
 * @returns debounced value
 */
export function useDebounce<T>(value: T, delay: number = 500): T {
  const [debouncedValue, setDebouncedValue] = useState<T>(value);

  useEffect(() => {
    // Set up the timeout
    const handler = setTimeout(() => {
      setDebouncedValue(value);
    }, delay);

    // Clean up the timeout if value changes (also on component unmount)
    return () => {
      clearTimeout(handler);
    };
  }, [value, delay]);

  return debouncedValue;
}
