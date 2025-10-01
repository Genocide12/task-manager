"""
Category schemas for request/response validation
"""
from typing import Optional
from datetime import datetime
from pydantic import BaseModel, validator, Field

class CategoryBase(BaseModel):
    """Base category schema with common fields"""
    name: str = Field(..., min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=1000)
    color: str = Field(default="#007bff", regex="^#[0-9a-fA-F]{6}$")
    icon: Optional[str] = Field(None, max_length=50)
    is_active: bool = True
    
    @validator('name')
    def name_not_empty(cls, v):
        if not v.strip():
            raise ValueError('Category name cannot be empty')
        return v.strip()

class CategoryCreate(CategoryBase):
    """Schema for category creation"""
    pass

class CategoryUpdate(BaseModel):
    """Schema for category updates"""
    name: Optional[str] = Field(None, min_length=1, max_length=100)
    description: Optional[str] = Field(None, max_length=1000)
    color: Optional[str] = Field(None, regex="^#[0-9a-fA-F]{6}$")
    icon: Optional[str] = Field(None, max_length=50)
    is_active: Optional[bool] = None
    
    @validator('name')
    def name_not_empty(cls, v):
        if v is not None and not v.strip():
            raise ValueError('Category name cannot be empty')
        return v.strip() if v else v

class CategoryResponse(CategoryBase):
    """Schema for category response"""
    id: int
    owner_id: int
    created_at: datetime
    updated_at: datetime
    task_count: int = 0
    completed_task_count: int = 0
    owner_username: Optional[str] = None
    
    class Config:
        from_attributes = True

class CategorySummary(BaseModel):
    """Schema for category summary/list view"""
    id: int
    name: str
    color: str
    icon: Optional[str]
    is_active: bool
    task_count: int = 0
    completed_task_count: int = 0
    completion_rate: float = 0.0
    
    class Config:
        from_attributes = True