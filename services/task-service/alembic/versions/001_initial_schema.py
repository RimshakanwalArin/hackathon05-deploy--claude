"""[T010-T014] Initial database schema

Create all core tables for Phase V Task Management Service:
- task: Main task entity
- reminder: Task reminders with recurrence support
- recurrence_rule: Recurrence configuration
- task_event: Audit trail (append-only)
- tag: Task tags/categories
- task_tag: Many-to-many association

Revision ID: 001_initial
Revises: None
Create Date: 2025-12-29

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '001_initial'
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Create initial schema with all tables"""

    # Create enum types (PostgreSQL enums)
    sa.Enum('New', 'In Progress', 'Complete', 'Archived', name='taskstatusenum').create(op.get_bind())
    sa.Enum('Low', 'Medium', 'High', name='taskpriorityenum').create(op.get_bind())
    sa.Enum('Pending', 'Sent', 'Dismissed', name='reminderstatusenum').create(op.get_bind())
    sa.Enum('Daily', 'Weekly', 'Bi-Weekly', 'Monthly', name='recurrencefrequencyenum').create(op.get_bind())
    sa.Enum('Created', 'Updated', 'Completed', 'Archived', 'Deleted', 'ReminderSet', 'ReminderSent', 'TagAdded', 'TagRemoved', name='taskeventtypeenum').create(op.get_bind())

    # Create task table
    op.create_table(
        'task',
        sa.Column('id', sa.String(36), nullable=False),
        sa.Column('user_id', sa.String(36), nullable=False),
        sa.Column('title', sa.String(255), nullable=False),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('due_date', sa.DateTime(), nullable=True),
        sa.Column('priority', sa.Enum('Low', 'Medium', 'High', name='taskpriorityenum'), nullable=False, server_default='Medium'),
        sa.Column('status', sa.Enum('New', 'In Progress', 'Complete', 'Archived', name='taskstatusenum'), nullable=False, server_default='New'),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint('id', name='pk_task'),
        sa.UniqueConstraint('id', name='uq_task_id'),
    )
    op.create_index('idx_task_user_id', 'task', ['user_id'])
    op.create_index('idx_task_status', 'task', ['status'])
    op.create_index('idx_task_priority', 'task', ['priority'])
    op.create_index('idx_task_due_date', 'task', ['due_date'])
    op.create_index('idx_task_created_at', 'task', ['created_at'])
    op.create_index('idx_task_user_status', 'task', ['user_id', 'status'])

    # Create recurrence_rule table
    op.create_table(
        'recurrence_rule',
        sa.Column('id', sa.String(36), nullable=False),
        sa.Column('user_id', sa.String(36), nullable=False),
        sa.Column('frequency', sa.Enum('Daily', 'Weekly', 'Bi-Weekly', 'Monthly', name='recurrencefrequencyenum'), nullable=False),
        sa.Column('interval', sa.Integer(), nullable=False, server_default='1'),
        sa.Column('end_date', sa.DateTime(), nullable=True),
        sa.Column('days_of_week', sa.Integer(), nullable=False, server_default='0'),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint('id', name='pk_recurrence_rule'),
        sa.UniqueConstraint('id', name='uq_recurrence_rule_id'),
    )
    op.create_index('idx_recurrence_rule_user_id', 'recurrence_rule', ['user_id'])
    op.create_index('idx_recurrence_rule_frequency', 'recurrence_rule', ['frequency'])

    # Create reminder table
    op.create_table(
        'reminder',
        sa.Column('id', sa.String(36), nullable=False),
        sa.Column('task_id', sa.String(36), nullable=False),
        sa.Column('user_id', sa.String(36), nullable=False),
        sa.Column('reminder_time', sa.DateTime(), nullable=False),
        sa.Column('status', sa.Enum('Pending', 'Sent', 'Dismissed', name='reminderstatusenum'), nullable=False, server_default='Pending'),
        sa.Column('recurrence_rule_id', sa.String(36), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['task_id'], ['task.id'], ondelete='CASCADE', name='fk_reminder_task_id'),
        sa.ForeignKeyConstraint(['recurrence_rule_id'], ['recurrence_rule.id'], name='fk_reminder_recurrence_rule_id'),
        sa.PrimaryKeyConstraint('id', name='pk_reminder'),
        sa.UniqueConstraint('id', name='uq_reminder_id'),
    )
    op.create_index('idx_reminder_task_id', 'reminder', ['task_id'])
    op.create_index('idx_reminder_user_id', 'reminder', ['user_id'])
    op.create_index('idx_reminder_status', 'reminder', ['status'])
    op.create_index('idx_reminder_time', 'reminder', ['reminder_time'])
    op.create_index('idx_reminder_user_status', 'reminder', ['user_id', 'status'])

    # Create task_event table (append-only audit trail)
    op.create_table(
        'task_event',
        sa.Column('id', sa.String(36), nullable=False),
        sa.Column('task_id', sa.String(36), nullable=True),
        sa.Column('user_id', sa.String(36), nullable=False),
        sa.Column('event_type', sa.Enum('Created', 'Updated', 'Completed', 'Archived', 'Deleted', 'ReminderSet', 'ReminderSent', 'TagAdded', 'TagRemoved', name='taskeventtypeenum'), nullable=False),
        sa.Column('old_values', sa.Text(), nullable=True),
        sa.Column('new_values', sa.Text(), nullable=True),
        sa.Column('changes', sa.Text(), nullable=True),
        sa.Column('source', sa.String(50), nullable=False, server_default='API'),
        sa.Column('ip_address', sa.String(45), nullable=True),
        sa.Column('user_agent', sa.String(255), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['task_id'], ['task.id'], ondelete='SET NULL', name='fk_task_event_task_id'),
        sa.PrimaryKeyConstraint('id', name='pk_task_event'),
        sa.UniqueConstraint('id', name='uq_task_event_id'),
    )
    op.create_index('idx_task_event_task_id', 'task_event', ['task_id'])
    op.create_index('idx_task_event_user_id', 'task_event', ['user_id'])
    op.create_index('idx_task_event_type', 'task_event', ['event_type'])
    op.create_index('idx_task_event_created_at', 'task_event', ['created_at'])
    op.create_index('idx_task_event_user_created', 'task_event', ['user_id', 'created_at'])

    # Create tag table
    op.create_table(
        'tag',
        sa.Column('id', sa.String(36), nullable=False),
        sa.Column('user_id', sa.String(36), nullable=False),
        sa.Column('name', sa.String(50), nullable=False),
        sa.Column('color', sa.String(7), nullable=False, server_default='#808080'),
        sa.Column('description', sa.Text(), nullable=True),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.Column('updated_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.PrimaryKeyConstraint('id', name='pk_tag'),
        sa.UniqueConstraint('user_id', 'name', name='uq_tag_user_name'),
        sa.UniqueConstraint('id', name='uq_tag_id'),
    )
    op.create_index('idx_tag_user_id', 'tag', ['user_id'])
    op.create_index('idx_tag_name', 'tag', ['name'])
    op.create_index('idx_tag_user_name', 'tag', ['user_id', 'name'])

    # Create task_tag association table
    op.create_table(
        'task_tag',
        sa.Column('task_id', sa.String(36), nullable=False),
        sa.Column('tag_id', sa.String(36), nullable=False),
        sa.Column('created_at', sa.DateTime(), nullable=False, server_default=sa.func.now()),
        sa.ForeignKeyConstraint(['tag_id'], ['tag.id'], ondelete='CASCADE', name='fk_task_tag_tag_id'),
        sa.ForeignKeyConstraint(['task_id'], ['task.id'], ondelete='CASCADE', name='fk_task_tag_task_id'),
        sa.PrimaryKeyConstraint('task_id', 'tag_id', name='pk_task_tag'),
    )
    op.create_index('idx_task_tag_tag_id', 'task_tag', ['tag_id'])
    op.create_index('idx_task_tag_task_id', 'task_tag', ['task_id'])


def downgrade() -> None:
    """Drop all tables and enums"""

    # Drop tables in reverse dependency order
    op.drop_table('task_tag')
    op.drop_table('tag')
    op.drop_table('task_event')
    op.drop_table('reminder')
    op.drop_table('recurrence_rule')
    op.drop_table('task')

    # Drop enum types
    sa.Enum('Created', 'Updated', 'Completed', 'Archived', 'Deleted', 'ReminderSet', 'ReminderSent', 'TagAdded', 'TagRemoved', name='taskeventtypeenum').drop(op.get_bind())
    sa.Enum('Daily', 'Weekly', 'Bi-Weekly', 'Monthly', name='recurrencefrequencyenum').drop(op.get_bind())
    sa.Enum('Pending', 'Sent', 'Dismissed', name='reminderstatusenum').drop(op.get_bind())
    sa.Enum('Low', 'Medium', 'High', name='taskpriorityenum').drop(op.get_bind())
    sa.Enum('New', 'In Progress', 'Complete', 'Archived', name='taskstatusenum').drop(op.get_bind())
