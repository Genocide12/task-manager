"""
Category repository with task relationship methods
"""
from typing import List, Optional, Dict, Any
from sqlalchemy import select, func, and_
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from .base import BaseRepository
from ..models.category import Category
from ..models.task import Task, TaskStatus

class CategoryRepository(BaseRepository[Category]):
    """Category repository with task relationship methods"""
    
    def __init__(self, db: AsyncSession):
        super().__init__(Category, db)
    
    async def get_user_categories(self, user_id: int, include_inactive: bool = False) -> List[Category]:
        """Get categories for specific user"""
        filters = {"owner_id": user_id}
        
        if not include_inactive:
            filters["is_active"] = True
        
        return await self.get_multi(
            filters=filters,
            order_by="name",
            load_relations=["tasks"]
        )
    
    async def get_category_with_stats(self, category_id: int) -> Optional[Dict[str, Any]]:
        """Get category with task statistics"""
        category = await self.get(category_id, load_relations=["owner"])
        if not category:
            return None
        
        # Get task statistics for this category
        task_stats = await self.db.execute(
            select(
                func.count(Task.id).label('total_tasks'),
                func.count(Task.id).filter(Task.status == TaskStatus.DONE).label('completed_tasks')
            ).where(Task.category_id == category_id)
        )
        
        stats = task_stats.first()
        total_tasks = stats.total_tasks or 0
        completed_tasks = stats.completed_tasks or 0
        completion_rate = (completed_tasks / total_tasks * 100) if total_tasks > 0 else 0.0
        
        return {
            "id": category.id,
            "name": category.name,
            "description": category.description,
            "color": category.color,
            "icon": category.icon,
            "is_active": category.is_active,
            "owner_id": category.owner_id,
            "owner_username": category.owner.username if category.owner else None,
            "created_at": category.created_at,
            "updated_at": category.updated_at,
            "task_count": total_tasks,
            "completed_task_count": completed_tasks,
            "completion_rate": round(completion_rate, 2)
        }
    
    async def get_categories_with_stats(self, user_id: int) -> List[Dict[str, Any]]:
        """Get all user categories with task statistics"""
        categories = await self.get_user_categories(user_id, include_inactive=True)
        result = []
        
        for category in categories:
            stats = await self.get_category_with_stats(category.id)
            if stats:
                result.append(stats)
        
        return result
    
    async def name_exists_for_user(
        self, 
        user_id: int, 
        name: str, 
        exclude_category_id: Optional[int] = None
    ) -> bool:
        """Check if category name exists for user"""
        query = select(func.count(Category.id)).where(
            and_(
                Category.owner_id == user_id,
                Category.name == name
            )
        )
        
        if exclude_category_id:
            query = query.where(Category.id != exclude_category_id)
        
        result = await self.db.execute(query)
        count = result.scalar() or 0
        return count > 0
    
    async def deactivate_category(self, category_id: int) -> bool:
        """Deactivate category (soft delete)"""
        result = await self.update(category_id, is_active=False)
        return result is not None
    
    async def activate_category(self, category_id: int) -> bool:
        """Activate category"""
        result = await self.update(category_id, is_active=True)
        return result is not None