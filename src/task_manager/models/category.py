"""
Category model for organizing tasks
"""
from typing import List, Optional, TYPE_CHECKING
from sqlalchemy import String, Text, ForeignKey, Boolean
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

if TYPE_CHECKING:
    from .user import User
    from .task import Task

class Category(Base):
    """Category model for task organization"""
    
    name: Mapped[str] = mapped_column(String(100))
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    color: Mapped[str] = mapped_column(String(7), default="#007bff")  # Hex color
    icon: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    
    # Foreign keys
    owner_id: Mapped[int] = mapped_column(
        ForeignKey("user.id", ondelete="CASCADE")
    )
    
    # Relationships
    owner: Mapped["User"] = relationship(
        "User", 
        back_populates="categories"
    )
    
    tasks: Mapped[List["Task"]] = relationship(
        "Task", 
        back_populates="category",
        cascade="all, delete-orphan"
    )
    
    def __repr__(self) -> str:
        return f"<Category(name='{self.name}', owner='{self.owner.username if self.owner else None}')>"