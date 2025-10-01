"""
Task model with comprehensive task management features
"""
from enum import Enum
from typing import Optional, List, TYPE_CHECKING
from datetime import datetime
from sqlalchemy import String, Text, DateTime, ForeignKey, Enum as SQLEnum, Integer
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

if TYPE_CHECKING:
    from .user import User
    from .category import Category
    from .comment import Comment

class TaskStatus(str, Enum):
    """Task status enumeration"""
    TODO = "todo"
    IN_PROGRESS = "in_progress"
    IN_REVIEW = "in_review"
    DONE = "done"
    CANCELLED = "cancelled"
    ON_HOLD = "on_hold"

class TaskPriority(str, Enum):
    """Task priority enumeration"""
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"
    URGENT = "urgent"

class Task(Base):
    """Comprehensive task model"""
    
    # Basic task information
    title: Mapped[str] = mapped_column(String(200))
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # Status and priority
    status: Mapped[TaskStatus] = mapped_column(
        SQLEnum(TaskStatus), 
        default=TaskStatus.TODO,
        index=True
    )
    priority: Mapped[TaskPriority] = mapped_column(
        SQLEnum(TaskPriority), 
        default=TaskPriority.MEDIUM,
        index=True
    )
    
    # Time management
    due_date: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), 
        nullable=True,
        index=True
    )
    started_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), 
        nullable=True
    )
    completed_at: Mapped[Optional[datetime]] = mapped_column(
        DateTime(timezone=True), 
        nullable=True
    )
    
    # Progress tracking
    progress: Mapped[int] = mapped_column(Integer, default=0)  # 0-100%
    estimated_hours: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    actual_hours: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    
    # Tags and labels
    tags: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)  # JSON or comma-separated
    
    # Foreign keys
    owner_id: Mapped[int] = mapped_column(
        ForeignKey("user.id", ondelete="CASCADE"),
        index=True
    )
    category_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("category.id", ondelete="SET NULL"),
        nullable=True,
        index=True
    )
    parent_task_id: Mapped[Optional[int]] = mapped_column(
        ForeignKey("task.id", ondelete="CASCADE"),
        nullable=True
    )
    
    # Relationships
    owner: Mapped["User"] = relationship(
        "User", 
        back_populates="tasks"
    )
    
    category: Mapped[Optional["Category"]] = relationship(
        "Category", 
        back_populates="tasks"
    )
    
    comments: Mapped[List["Comment"]] = relationship(
        "Comment", 
        back_populates="task",
        cascade="all, delete-orphan"
    )
    
    # Self-referencing relationship for subtasks
    parent_task: Mapped[Optional["Task"]] = relationship(
        "Task", 
        remote_side="Task.id",
        back_populates="subtasks"
    )
    
    subtasks: Mapped[List["Task"]] = relationship(
        "Task",
        back_populates="parent_task",
        cascade="all, delete-orphan"
    )
    
    @property
    def is_overdue(self) -> bool:
        """Check if task is overdue"""
        if not self.due_date or self.status in [TaskStatus.DONE, TaskStatus.CANCELLED]:
            return False
        return datetime.utcnow() > self.due_date
    
    @property
    def days_until_due(self) -> Optional[int]:
        """Get days until due date"""
        if not self.due_date:
            return None
        delta = self.due_date.date() - datetime.utcnow().date()
        return delta.days
    
    @property
    def tag_list(self) -> List[str]:
        """Get list of tags"""
        if not self.tags:
            return []
        return [tag.strip() for tag in self.tags.split(",") if tag.strip()]
    
    def mark_completed(self):
        """Mark task as completed"""
        self.status = TaskStatus.DONE
        self.completed_at = datetime.utcnow()
        self.progress = 100
    
    def mark_in_progress(self):
        """Mark task as in progress"""
        if self.status == TaskStatus.TODO:
            self.started_at = datetime.utcnow()
        self.status = TaskStatus.IN_PROGRESS
    
    def __repr__(self) -> str:
        return f"<Task(title='{self.title}', status='{self.status.value}', priority='{self.priority.value}')>"