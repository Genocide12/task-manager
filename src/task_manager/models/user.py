"""
User model with authentication fields
"""
from typing import List, TYPE_CHECKING
from sqlalchemy import String, Boolean, Text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

if TYPE_CHECKING:
    from .task import Task
    from .category import Category
    from .comment import Comment

class User(Base):
    """User model with authentication and profile data"""
    
    # Authentication fields
    email: Mapped[str] = mapped_column(String(255), unique=True, index=True)
    username: Mapped[str] = mapped_column(String(100), unique=True, index=True)
    hashed_password: Mapped[str] = mapped_column(String(255))
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    is_superuser: Mapped[bool] = mapped_column(Boolean, default=False)
    is_verified: Mapped[bool] = mapped_column(Boolean, default=False)
    
    # Profile fields
    first_name: Mapped[str] = mapped_column(String(100), nullable=True)
    last_name: Mapped[str] = mapped_column(String(100), nullable=True)
    bio: Mapped[str] = mapped_column(Text, nullable=True)
    avatar_url: Mapped[str] = mapped_column(String(500), nullable=True)
    
    # Relationships
    tasks: Mapped[List["Task"]] = relationship(
        "Task", 
        back_populates="owner",
        cascade="all, delete-orphan",
        lazy="dynamic"
    )
    
    categories: Mapped[List["Category"]] = relationship(
        "Category", 
        back_populates="owner",
        cascade="all, delete-orphan"
    )
    
    comments: Mapped[List["Comment"]] = relationship(
        "Comment", 
        back_populates="author",
        cascade="all, delete-orphan"
    )
    
    @property
    def full_name(self) -> str:
        """Get user's full name"""
        if self.first_name and self.last_name:
            return f"{self.first_name} {self.last_name}"
        return self.username
    
    @property
    def display_name(self) -> str:
        """Get display name for UI"""
        return self.full_name or self.username
    
    def __repr__(self) -> str:
        return f"<User(username='{self.username}', email='{self.email}')>"