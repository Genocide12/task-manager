"""
Comment schemas for request/response validation
"""
from datetime import datetime
from pydantic import BaseModel, Field

class CommentBase(BaseModel):
    """Base comment schema with common fields"""
    content: str = Field(..., min_length=1, max_length=5000)

class CommentCreate(CommentBase):
    """Schema for comment creation"""
    task_id: int

class CommentUpdate(BaseModel):
    """Schema for comment updates"""
    content: str = Field(..., min_length=1, max_length=5000)

class CommentResponse(CommentBase):
    """Schema for comment response"""
    id: int
    task_id: int
    author_id: int
    is_edited: bool
    created_at: datetime
    updated_at: datetime
    
    # Related data
    author_username: str
    author_display_name: str
    author_avatar_url: str | None = None
    
    class Config:
        from_attributes = True