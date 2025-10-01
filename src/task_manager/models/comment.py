"""
Comment model for task discussions
"""
from typing import TYPE_CHECKING
from sqlalchemy import String, Text, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .base import Base

if TYPE_CHECKING:
    from .user import User
    from .task import Task

class Comment(Base):
    """Comment model for task discussions and updates"""
    
    content: Mapped[str] = mapped_column(Text)
    is_edited: Mapped[bool] = mapped_column(default=False)
    
    # Foreign keys
    author_id: Mapped[int] = mapped_column(
        ForeignKey("user.id", ondelete="CASCADE"),
        index=True
    )
    task_id: Mapped[int] = mapped_column(
        ForeignKey("task.id", ondelete="CASCADE"),
        index=True
    )
    
    # Relationships
    author: Mapped["User"] = relationship(
        "User", 
        back_populates="comments"
    )
    
    task: Mapped["Task"] = relationship(
        "Task", 
        back_populates="comments"
    )
    
    def __repr__(self) -> str:
        content_preview = self.content[:50] + "..." if len(self.content) > 50 else self.content
        return f"<Comment(author='{self.author.username if self.author else None}', content='{content_preview}')>"