"""
User repository with authentication and profile methods
"""
from typing import Optional, List
from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from .base import BaseRepository
from ..models.user import User
from ..models.task import Task, TaskStatus
from ..models.category import Category

class UserRepository(BaseRepository[User]):
    """User repository with authentication and profile methods"""
    
    def __init__(self, db: AsyncSession):
        super().__init__(User, db)
    
    async def get_by_email(self, email: str) -> Optional[User]:
        """Get user by email"""
        return await self.get_by_field("email", email)
    
    async def get_by_username(self, username: str) -> Optional[User]:
        """Get user by username"""
        return await self.get_by_field("username", username)
    
    async def get_by_email_or_username(self, identifier: str) -> Optional[User]:
        """Get user by email or username"""
        result = await self.db.execute(
            select(User).where(
                (User.email == identifier) | (User.username == identifier)
            )
        )
        return result.scalar_one_or_none()
    
    async def email_exists(self, email: str, exclude_user_id: Optional[int] = None) -> bool:
        """Check if email is already taken"""
        query = select(func.count(User.id)).where(User.email == email)
        
        if exclude_user_id:
            query = query.where(User.id != exclude_user_id)
        
        result = await self.db.execute(query)
        count = result.scalar() or 0
        return count > 0
    
    async def username_exists(self, username: str, exclude_user_id: Optional[int] = None) -> bool:
        """Check if username is already taken"""
        query = select(func.count(User.id)).where(User.username == username)
        
        if exclude_user_id:
            query = query.where(User.id != exclude_user_id)
        
        result = await self.db.execute(query)
        count = result.scalar() or 0
        return count > 0
    
    async def get_user_profile(self, user_id: int) -> Optional[dict]:
        """Get user profile with statistics"""
        user = await self.get(user_id)
        if not user:
            return None
        
        # Get task statistics
        task_stats = await self.db.execute(
            select(
                func.count(Task.id).label('total_tasks'),
                func.count(Task.id).filter(Task.status == TaskStatus.DONE).label('completed_tasks')
            ).where(Task.owner_id == user_id)
        )
        stats = task_stats.first()
        
        # Get category count
        category_count = await self.db.execute(
            select(func.count(Category.id)).where(Category.owner_id == user_id)
        )
        
        return {
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "full_name": user.full_name,
            "display_name": user.display_name,
            "bio": user.bio,
            "avatar_url": user.avatar_url,
            "is_active": user.is_active,
            "is_verified": user.is_verified,
            "created_at": user.created_at,
            "task_count": stats.total_tasks or 0,
            "completed_task_count": stats.completed_tasks or 0,
            "category_count": category_count.scalar() or 0
        }
    
    async def get_active_users(self, limit: int = 100) -> List[User]:
        """Get active users"""
        return await self.get_multi(
            limit=limit,
            filters={"is_active": True},
            order_by="created_at",
            order_dir="desc"
        )
    
    async def search_users(self, query: str, limit: int = 50) -> List[User]:
        """Search users by username, email, or name"""
        return await self.get_multi(
            limit=limit,
            search_fields=["username", "email", "first_name", "last_name"],
            search_term=query,
            filters={"is_active": True},
            order_by="username"
        )
    
    async def deactivate_user(self, user_id: int) -> bool:
        """Deactivate user account"""
        result = await self.update(user_id, is_active=False)
        return result is not None
    
    async def activate_user(self, user_id: int) -> bool:
        """Activate user account"""
        result = await self.update(user_id, is_active=True)
        return result is not None
    
    async def verify_user(self, user_id: int) -> bool:
        """Verify user email"""
        result = await self.update(user_id, is_verified=True)
        return result is not None