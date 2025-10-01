"""
Comment repository for task discussions
"""
from typing import List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from .base import BaseRepository
from ..models.comment import Comment

class CommentRepository(BaseRepository[Comment]):
    """Comment repository for task discussions"""
    
    def __init__(self, db: AsyncSession):
        super().__init__(Comment, db)
    
    async def get_task_comments(self, task_id: int) -> List[Comment]:
        """Get all comments for a specific task"""
        return await self.get_multi(
            filters={"task_id": task_id},
            order_by="created_at",
            order_dir="asc",
            load_relations=["author"]
        )
    
    async def get_user_comments(self, user_id: int, limit: int = 50) -> List[Comment]:
        """Get comments by specific user"""
        return await self.get_multi(
            filters={"author_id": user_id},
            limit=limit,
            order_by="created_at",
            order_dir="desc",
            load_relations=["task", "author"]
        )
    
    async def mark_as_edited(self, comment_id: int) -> bool:
        """Mark comment as edited"""
        result = await self.update(comment_id, is_edited=True)
        return result is not None