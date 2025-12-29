// [T007] TaskList Component Tests

import React from 'react';
import { render, screen } from '@testing-library/react';
import TaskList from './TaskList';
import { Task, TaskStatus, TaskPriority } from '@/types';

describe('TaskList Component', () => {
  const mockTask: Task = {
    id: '1',
    user_id: 'user-1',
    title: 'Test Task',
    description: 'Test Description',
    due_date: '2025-12-31T23:59:59Z',
    priority: TaskPriority.High,
    status: TaskStatus.New,
    created_at: '2025-12-29T00:00:00Z',
    updated_at: '2025-12-29T00:00:00Z',
  };

  it('renders empty state when no tasks', () => {
    render(<TaskList tasks={[]} />);
    expect(screen.getByText(/No tasks found/i)).toBeInTheDocument();
  });

  it('renders loading state', () => {
    render(<TaskList tasks={[]} loading={true} />);
    expect(screen.getByText(/Loading tasks/i)).toBeInTheDocument();
  });

  it('renders task list with tasks', () => {
    render(<TaskList tasks={[mockTask]} />);
    expect(screen.getByText('Test Task')).toBeInTheDocument();
    expect(screen.getByText('Test Description')).toBeInTheDocument();
  });

  it('displays task count', () => {
    render(<TaskList tasks={[mockTask]} />);
    expect(screen.getByText(/Tasks \(1\)/i)).toBeInTheDocument();
  });

  it('calls onCompleteClick when complete button is clicked', () => {
    const mockOnComplete = jest.fn();
    render(<TaskList tasks={[mockTask]} onCompleteClick={mockOnComplete} />);

    const completeButton = screen.getByTitle('Mark as complete');
    completeButton.click();

    expect(mockOnComplete).toHaveBeenCalledWith(mockTask);
  });

  it('calls onDeleteClick when delete button is clicked', () => {
    const mockOnDelete = jest.fn();
    render(<TaskList tasks={[mockTask]} onDeleteClick={mockOnDelete} />);

    const deleteButton = screen.getByTitle('Delete task');
    deleteButton.click();

    expect(mockOnDelete).toHaveBeenCalledWith(mockTask);
  });

  it('calls onEditClick when edit button is clicked', () => {
    const mockOnEdit = jest.fn();
    render(<TaskList tasks={[mockTask]} onEditClick={mockOnEdit} />);

    const editButton = screen.getByTitle('Edit task');
    editButton.click();

    expect(mockOnEdit).toHaveBeenCalledWith(mockTask);
  });

  it('calls onTaskClick when task content is clicked', () => {
    const mockOnClick = jest.fn();
    render(<TaskList tasks={[mockTask]} onTaskClick={mockOnClick} />);

    const taskContent = screen.getByText('Test Task').closest('.task-item-content');
    taskContent?.click();

    expect(mockOnClick).toHaveBeenCalledWith(mockTask);
  });

  it('displays priority badge', () => {
    render(<TaskList tasks={[mockTask]} />);
    expect(screen.getByText('High')).toBeInTheDocument();
  });

  it('displays status badge', () => {
    render(<TaskList tasks={[mockTask]} />);
    expect(screen.getByText(TaskStatus.New)).toBeInTheDocument();
  });

  it('hides complete button for completed tasks', () => {
    const completedTask: Task = { ...mockTask, status: TaskStatus.Complete };
    render(<TaskList tasks={[completedTask]} />);

    const completeButtons = screen.queryAllByTitle('Mark as complete');
    expect(completeButtons.length).toBe(0);
  });
});
