"""
Task schemas for request/response validation
"""
from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, validator, Field

from ..models.task import TaskStatus, TaskPriority

class TaskBase(BaseModel):
    """Base task schema with common fields"""
    title: str = Field(..., min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=5000)
    status: TaskStatus = TaskStatus.TODO
    priority: TaskPriority = TaskPriority.MEDIUM
    due_date: Optional[datetime] = None
    estimated_hours: Optional[int] = Field(None, ge=0, le=1000)
    tags: Optional[str] = Field(None, max_length=500)
    category_id: Optional[int] = None
    parent_task_id: Optional[int] = None
    
    @validator('due_date')
    def due_date_future(cls, v):
        if v and v < datetime.utcnow():
            raise ValueError('Due date must be in the future')
        return v

class TaskCreate(TaskBase):
    """Schema for task creation"""
    pass

class TaskUpdate(BaseModel):
    """Schema for task updates"""
    title: Optional[str] = Field(None, min_length=1, max_length=200)
    description: Optional[str] = Field(None, max_length=5000)
    status: Optional[TaskStatus] = None
    priority: Optional[TaskPriority] = None
    due_date: Optional[datetime] = None
    progress: Optional[int] = Field(None, ge=0, le=100)
    estimated_hours: Optional[int] = Field(None, ge=0, le=1000)
    actual_hours: Optional[int] = Field(None, ge=0, le=1000)
    tags: Optional[str] = Field(None, max_length=500)
    category_id: Optional[int] = None
    
    @validator('due_date')
    def due_date_future(cls, v):
        if v and v < datetime.utcnow():
            raise ValueError('Due date must be in the future')
        return v

class TaskResponse(TaskBase):
    """Schema for task response"""
    id: int
    owner_id: int
    progress: int
    actual_hours: Optional[int]
    started_at: Optional[datetime]
    completed_at: Optional[datetime]
    created_at: datetime
    updated_at: datetime
    is_overdue: bool
    days_until_due: Optional[int]
    tag_list: List[str]
    
    # Related data
    owner_username: Optional[str] = None
    category_name: Optional[str] = None
    comment_count: int = 0
    subtask_count: int = 0
    
    class Config:
        from_attributes = True

class TaskSummary(BaseModel):
    """Schema for task summary/list view"""
    id: int
    title: str
    status: TaskStatus
    priority: TaskPriority
    due_date: Optional[datetime]
    progress: int
    created_at: datetime
    is_overdue: bool
    owner_username: str
    category_name: Optional[str]
    comment_count: int = 0
    
    class Config:
        from_attributes = True

class TaskStats(BaseModel):
    """Schema for task statistics"""
    total_tasks: int = 0
    todo_tasks: int = 0
    in_progress_tasks: int = 0
    completed_tasks: int = 0
    overdue_tasks: int = 0
    high_priority_tasks: int = 0
    tasks_due_today: int = 0
    tasks_due_this_week: int = 0
    completion_rate: float = 0.0
    average_completion_days: Optional[float] = None

class TaskFilter(BaseModel):
    """Schema for task filtering"""
    status: Optional[TaskStatus] = None
    priority: Optional[TaskPriority] = None
    category_id: Optional[int] = None
    owner_id: Optional[int] = None
    due_before: Optional[datetime] = None
    due_after: Optional[datetime] = None
    created_before: Optional[datetime] = None
    created_after: Optional[datetime] = None
    tags: Optional[str] = None
    search: Optional[str] = None
    is_overdue: Optional[bool] = None
    
class TaskSort(BaseModel):
    """Schema for task sorting"""
    field: str = Field(default="created_at", regex="^(created_at|updated_at|due_date|priority|status|title)$")
    order: str = Field(default="desc", regex="^(asc|desc)$")