// Reminder/Alarm Service
// Manages task reminders with notifications and sound alerts

interface ReminderData {
  taskId: string;
  taskTitle: string;
  reminderTimeStr: string; // HH:MM format
  createdAt: number;
}

const REMINDERS_KEY = 'task_reminders';
const REMINDER_TIMES_KEY = 'task_reminder_times'; // Store reminder times for display
const reminders = new Map<string, NodeJS.Timeout>();
let activeOscillators: OscillatorNode[] = [];
let audioContext: AudioContext | null = null;

/**
 * Store reminder time for task (for display purposes)
 */
export function storeReminderTime(taskId: string, reminderTime: string): void {
  try {
    const existingTimes = getReminderTimes();
    existingTimes[taskId] = reminderTime;
    localStorage.setItem(REMINDER_TIMES_KEY, JSON.stringify(existingTimes));
  } catch (error) {
    console.error('Error storing reminder time:', error);
  }
}

/**
 * Get reminder time for a task
 */
export function getReminderTime(taskId: string): string | null {
  try {
    const times = getReminderTimes();
    return times[taskId] || null;
  } catch (error) {
    console.error('Error getting reminder time:', error);
    return null;
  }
}

/**
 * Get all reminder times
 */
export function getReminderTimes(): Record<string, string> {
  try {
    const data = localStorage.getItem(REMINDER_TIMES_KEY);
    return data ? JSON.parse(data) : {};
  } catch (error) {
    console.error('Error reading reminder times from localStorage:', error);
    return {};
  }
}

/**
 * Delete reminder time for a task
 */
export function deleteReminderTime(taskId: string): void {
  try {
    const existingTimes = getReminderTimes();
    delete existingTimes[taskId];
    localStorage.setItem(REMINDER_TIMES_KEY, JSON.stringify(existingTimes));
  } catch (error) {
    console.error('Error deleting reminder time:', error);
  }
}

/**
 * Stop all active alarm sounds immediately
 */
export function stopAlarmSound(): void {
  try {
    activeOscillators.forEach(osc => {
      try {
        osc.stop();
      } catch (e) {
        // Already stopped
      }
    });
    activeOscillators = [];
  } catch (error) {
    console.error('Error stopping alarm sound:', error);
  }
}

/**
 * Calculate milliseconds until target time (HH:MM format)
 * If target time has passed today, schedules for tomorrow
 */
function calculateMsUntilTime(timeStr: string): number {
  const [hours, minutes] = timeStr.split(':').map(Number);
  const now = new Date();
  let targetTime = new Date();

  targetTime.setHours(hours, minutes, 0, 0);

  // If target time is in the past, schedule for tomorrow
  if (targetTime <= now) {
    targetTime.setDate(targetTime.getDate() + 1);
  }

  return targetTime.getTime() - now.getTime();
}

/**
 * Request browser notification permission
 */
export async function requestNotificationPermission(): Promise<boolean> {
  if (!('Notification' in window)) {
    console.log('This browser does not support notifications');
    return false;
  }

  if (Notification.permission === 'granted') {
    return true;
  }

  if (Notification.permission !== 'denied') {
    const permission = await Notification.requestPermission();
    return permission === 'granted';
  }

  return false;
}

/**
 * Play alarm sound for 30 seconds with beeping pattern
 */
export function playAlarmSound(): void {
  // Create an audio context to play a beep/alarm sound
  try {
    // Stop any existing alarms first
    stopAlarmSound();

    if (!audioContext) {
      audioContext = new (window.AudioContext || (window as any).webkitAudioContext)();
    }

    const ctx = audioContext;
    const startTime = ctx.currentTime;
    const alarmDuration = 30; // 30 seconds

    // Create repeating beep pattern
    let currentTime = startTime;
    const beeperInterval = 0.5; // Beep every 0.5 seconds
    const beepDuration = 0.3; // Each beep lasts 0.3 seconds

    while (currentTime < startTime + alarmDuration) {
      const oscillator = ctx.createOscillator();
      const gainNode = ctx.createGain();

      oscillator.connect(gainNode);
      gainNode.connect(ctx.destination);

      // Alarm frequency (800Hz)
      oscillator.frequency.value = 800;
      oscillator.type = 'sine';

      // Set gain for this beep
      gainNode.gain.setValueAtTime(0.3, currentTime);
      gainNode.gain.exponentialRampToValueAtTime(0.01, currentTime + beepDuration);

      // Start and stop this beep
      oscillator.start(currentTime);
      oscillator.stop(currentTime + beepDuration);

      // Track this oscillator so we can stop it later
      activeOscillators.push(oscillator);

      currentTime += beeperInterval;
    }
  } catch (error) {
    console.error('Could not play alarm sound:', error);
  }
}

/**
 * Show browser notification
 */
export function showNotification(title: string, options?: NotificationOptions): void {
  if (Notification.permission === 'granted') {
    new Notification(title, {
      icon: '📝',
      badge: '⏰',
      ...options,
    });
  }
}

/**
 * Set reminder for a task at specific time (HH:MM format)
 */
export function setReminder(taskId: string, taskTitle: string, timeStr: string): void {
  // Clear existing reminder if any
  if (reminders.has(taskId)) {
    clearReminder(taskId);
  }

  // Calculate milliseconds until target time
  const msUntilTime = calculateMsUntilTime(timeStr);

  // Store reminder in localStorage
  const reminderData: ReminderData = {
    taskId,
    taskTitle,
    reminderTimeStr: timeStr,
    createdAt: Date.now(),
  };

  const existingReminders = getReminders();
  existingReminders[taskId] = reminderData;
  localStorage.setItem(REMINDERS_KEY, JSON.stringify(existingReminders));

  // Set timeout for reminder
  const timeoutId = setTimeout(() => {
    triggerReminder(taskId, taskTitle);
    // Remove from localStorage after triggering
    const reminders = getReminders();
    delete reminders[taskId];
    localStorage.setItem(REMINDERS_KEY, JSON.stringify(reminders));
  }, msUntilTime);

  reminders.set(taskId, timeoutId);
  console.log(`Reminder set for ${taskTitle} at ${timeStr} (in ${Math.round(msUntilTime / 1000 / 60)} minutes)`);
}

/**
 * Show alarm overlay with 3-shade gradient background
 */
function showAlarmOverlay(taskTitle: string): void {
  const alarmContainer = document.createElement('div');
  alarmContainer.id = `alarm-overlay-${Date.now()}`;
  alarmContainer.style.cssText = `
    position: fixed;
    top: 0;
    left: 0;
    right: 0;
    bottom: 0;
    background: linear-gradient(135deg, #ef4444 0%, #f97316 50%, #fbbf24 100%);
    display: flex;
    flex-direction: column;
    align-items: center;
    justify-content: center;
    z-index: 99999;
    animation: alarmPulse 0.6s ease-in-out infinite;
  `;

  const alarmIcon = document.createElement('div');
  alarmIcon.style.cssText = `
    font-size: 120px;
    margin-bottom: 30px;
    animation: alarmBounce 0.5s ease-in-out infinite;
  `;
  alarmIcon.textContent = '🔔';

  const titleText = document.createElement('h1');
  titleText.style.cssText = `
    color: white;
    font-size: 36px;
    font-weight: bold;
    margin: 20px;
    text-align: center;
    text-shadow: 2px 2px 4px rgba(0,0,0,0.3);
  `;
  titleText.textContent = taskTitle;

  const subtitleText = document.createElement('p');
  subtitleText.style.cssText = `
    color: white;
    font-size: 20px;
    margin: 10px;
    text-align: center;
    text-shadow: 1px 1px 3px rgba(0,0,0,0.2);
  `;
  subtitleText.textContent = '⏰ Time to work on your task!';

  const dismissBtn = document.createElement('button');
  dismissBtn.style.cssText = `
    margin-top: 40px;
    padding: 15px 40px;
    font-size: 18px;
    font-weight: bold;
    background-color: white;
    color: #ef4444;
    border: none;
    border-radius: 50px;
    cursor: pointer;
    transition: all 0.3s ease;
    box-shadow: 0 10px 30px rgba(0,0,0,0.2);
  `;
  dismissBtn.textContent = 'Dismiss Alarm';

  dismissBtn.onmouseover = () => {
    dismissBtn.style.transform = 'scale(1.05)';
    dismissBtn.style.boxShadow = '0 15px 40px rgba(0,0,0,0.3)';
  };

  dismissBtn.onmouseout = () => {
    dismissBtn.style.transform = 'scale(1)';
    dismissBtn.style.boxShadow = '0 10px 30px rgba(0,0,0,0.2)';
  };

  dismissBtn.onclick = () => {
    // Stop all alarm sounds immediately
    stopAlarmSound();

    // Remove alarm overlay
    alarmContainer.remove();

    // Remove styles from document
    const styleEl = document.getElementById('alarm-overlay-styles');
    if (styleEl) styleEl.remove();
  };

  alarmContainer.appendChild(alarmIcon);
  alarmContainer.appendChild(titleText);
  alarmContainer.appendChild(subtitleText);
  alarmContainer.appendChild(dismissBtn);

  // Add animations to document if not already there
  if (!document.getElementById('alarm-overlay-styles')) {
    const styleEl = document.createElement('style');
    styleEl.id = 'alarm-overlay-styles';
    styleEl.textContent = `
      @keyframes alarmPulse {
        0%, 100% { opacity: 1; }
        50% { opacity: 0.9; }
      }

      @keyframes alarmBounce {
        0%, 100% { transform: translateY(0) scale(1); }
        50% { transform: translateY(-20px) scale(1.1); }
      }
    `;
    document.head.appendChild(styleEl);
  }

  document.body.appendChild(alarmContainer);
}

/**
 * Trigger reminder with notification and sound
 */
export function triggerReminder(taskId: string, taskTitle: string): void {
  // Play alarm sound
  playAlarmSound();

  // Show alarm overlay with 3-shade gradient
  if (typeof window !== 'undefined') {
    showAlarmOverlay(taskTitle);
  }

  // Show notification
  showNotification(`⏰ Task Reminder: ${taskTitle}`, {
    body: 'Time to work on this task!',
    tag: taskId,
    requireInteraction: true, // User must interact to dismiss
  });

  console.log(`Reminder triggered for task: ${taskTitle}`);
}

/**
 * Clear reminder for a task
 */
export function clearReminder(taskId: string): void {
  if (reminders.has(taskId)) {
    clearTimeout(reminders.get(taskId)!);
    reminders.delete(taskId);
  }

  const existingReminders = getReminders();
  delete existingReminders[taskId];
  localStorage.setItem(REMINDERS_KEY, JSON.stringify(existingReminders));
}

/**
 * Get all reminders from localStorage
 */
export function getReminders(): Record<string, ReminderData> {
  try {
    const data = localStorage.getItem(REMINDERS_KEY);
    return data ? JSON.parse(data) : {};
  } catch (error) {
    console.error('Error reading reminders from localStorage:', error);
    return {};
  }
}

/**
 * Clear all reminders
 */
export function clearAllReminders(): void {
  reminders.forEach((timeoutId) => {
    clearTimeout(timeoutId);
  });
  reminders.clear();
  localStorage.removeItem(REMINDERS_KEY);
}

/**
 * Initialize reminders from localStorage on app load
 */
export function initializeReminders(): void {
  const existingReminders = getReminders();

  Object.values(existingReminders).forEach((reminder) => {
    // Recalculate time until target time
    const msUntilTime = calculateMsUntilTime(reminder.reminderTimeStr);

    if (msUntilTime > 0) {
      // Reminder still pending, re-set it
      setReminder(reminder.taskId, reminder.taskTitle, reminder.reminderTimeStr);
    } else {
      // Time has passed, remove from localStorage
      const reminders = getReminders();
      delete reminders[reminder.taskId];
      localStorage.setItem(REMINDERS_KEY, JSON.stringify(reminders));
    }
  });
}
