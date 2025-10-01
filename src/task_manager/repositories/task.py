"""
Task repository with advanced task management methods
"""
from typing import Optional, List, Dict, Any
from datetime import datetime, timedelta
from sqlalchemy import select, func, and_, or_, desc, case
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload, joinedload

from .base import BaseRepository
from ..models.task import Task, TaskStatus, TaskPriority
from ..models.user import User
from ..models.category import Category
from ..models.comment import Comment

class TaskRepository(BaseRepository[Task]):
    """Task repository with advanced task management methods"""
    
    def __init__(self, db: AsyncSession):
        super().__init__(Task, db)
    
    async def get_user_tasks(
        self,
        user_id: int,
        status: Optional[TaskStatus] = None,
        priority: Optional[TaskPriority] = None,
        category_id: Optional[int] = None,
        skip: int = 0,
        limit: int = 100,
        order_by: str = "created_at",
        order_dir: str = "desc"
    ) -> List[Task]:
        """Get tasks for specific user with filtering"""
        filters = {"owner_id": user_id}
        
        if status:
            filters["status"] = status
        if priority:
            filters["priority"] = priority
        if category_id:
            filters["category_id"] = category_id
        
        return await self.get_multi(
            skip=skip,
            limit=limit,
            filters=filters,
            order_by=order_by,
            order_dir=order_dir,
            load_relations=["owner", "category", "comments"]
        )
    
    async def get_overdue_tasks(self, user_id: Optional[int] = None) -> List[Task]:
        """Get overdue tasks"""
        query = select(Task).where(
            and_(
                Task.due_date < datetime.utcnow(),
                Task.status.notin_([TaskStatus.DONE, TaskStatus.CANCELLED])
            )
        )
        
        if user_id:
            query = query.where(Task.owner_id == user_id)
        
        query = query.options(
            selectinload(Task.owner),
            selectinload(Task.category)
        ).order_by(Task.due_date)
        
        result = await self.db.execute(query)
        return list(result.scalars().all())
    
    async def get_tasks_due_today(self, user_id: Optional[int] = None) -> List[Task]:
        """Get tasks due today"""
        today = datetime.utcnow().date()
        tomorrow = today + timedelta(days=1)
        
        query = select(Task).where(
            and_(
                Task.due_date >= today,
                Task.due_date < tomorrow,
                Task.status != TaskStatus.DONE
            )
        )
        
        if user_id:
            query = query.where(Task.owner_id == user_id)
        
        query = query.options(
            selectinload(Task.owner),
            selectinload(Task.category)
        ).order_by(Task.due_date)
        
        result = await self.db.execute(query)
        return list(result.scalars().all())
    
    async def get_tasks_due_this_week(self, user_id: Optional[int] = None) -> List[Task]:
        """Get tasks due this week"""
        today = datetime.utcnow().date()
        week_end = today + timedelta(days=7)
        
        query = select(Task).where(
            and_(
                Task.due_date >= today,
                Task.due_date <= week_end,
                Task.status != TaskStatus.DONE
            )
        )
        
        if user_id:
            query = query.where(Task.owner_id == user_id)
        
        query = query.options(
            selectinload(Task.owner),
            selectinload(Task.category)
        ).order_by(Task.due_date)
        
        result = await self.db.execute(query)
        return list(result.scalars().all())
    
    async def get_task_statistics(self, user_id: Optional[int] = None) -> Dict[str, Any]:
        """Get comprehensive task statistics"""
        base_query = select(Task)
        if user_id:
            base_query = base_query.where(Task.owner_id == user_id)
        
        # Basic counts
        stats_query = select(
            func.count(Task.id).label('total_tasks'),
            func.count(Task.id).filter(Task.status == TaskStatus.TODO).label('todo_tasks'),
            func.count(Task.id).filter(Task.status == TaskStatus.IN_PROGRESS).label('in_progress_tasks'),
            func.count(Task.id).filter(Task.status == TaskStatus.DONE).label('completed_tasks'),
            func.count(Task.id).filter(
                and_(
                    Task.due_date < datetime.utcnow(),
                    Task.status.notin_([TaskStatus.DONE, TaskStatus.CANCELLED])
                )
            ).label('overdue_tasks'),
            func.count(Task.id).filter(
                Task.priority.in_([TaskPriority.HIGH, TaskPriority.CRITICAL, TaskPriority.URGENT])
            ).label('high_priority_tasks')
        )
        
        if user_id:
            stats_query = stats_query.where(Task.owner_id == user_id)
        
        result = await self.db.execute(stats_query)
        stats = result.first()
        
        # Calculate completion rate
        total = stats.total_tasks or 0
        completed = stats.completed_tasks or 0
        completion_rate = (completed / total * 100) if total > 0 else 0.0
        
        # Get average completion days
        avg_query = select(
            func.avg(
                func.extract('epoch', Task.completed_at - Task.created_at) / 86400
            ).label('avg_days')
        ).where(
            and_(
                Task.status == TaskStatus.DONE,
                Task.completed_at.isnot(None)
            )
        )
        
        if user_id:
            avg_query = avg_query.where(Task.owner_id == user_id)
        
        avg_result = await self.db.execute(avg_query)
        avg_days = avg_result.scalar()
        
        return {
            "total_tasks": total,
            "todo_tasks": stats.todo_tasks or 0,
            "in_progress_tasks": stats.in_progress_tasks or 0,
            "completed_tasks": completed,
            "overdue_tasks": stats.overdue_tasks or 0,
            "high_priority_tasks": stats.high_priority_tasks or 0,
            "tasks_due_today": await self.count_tasks_due_today(user_id),
            "tasks_due_this_week": await self.count_tasks_due_this_week(user_id),
            "completion_rate": round(completion_rate, 2),
            "average_completion_days": round(avg_days, 1) if avg_days else None
        }
    
    async def count_tasks_due_today(self, user_id: Optional[int] = None) -> int:
        """Count tasks due today"""
        today = datetime.utcnow().date()
        tomorrow = today + timedelta(days=1)
        
        query = select(func.count(Task.id)).where(
            and_(
                Task.due_date >= today,
                Task.due_date < tomorrow,
                Task.status != TaskStatus.DONE
            )
        )
        
        if user_id:
            query = query.where(Task.owner_id == user_id)
        
        result = await self.db.execute(query)
        return result.scalar() or 0
    
    async def count_tasks_due_this_week(self, user_id: Optional[int] = None) -> int:
        """Count tasks due this week"""
        today = datetime.utcnow().date()
        week_end = today + timedelta(days=7)
        
        query = select(func.count(Task.id)).where(
            and_(
                Task.due_date >= today,
                Task.due_date <= week_end,
                Task.status != TaskStatus.DONE
            )
        )
        
        if user_id:
            query = query.where(Task.owner_id == user_id)
        
        result = await self.db.execute(query)
        return result.scalar() or 0
    
    async def search_tasks(
        self,
        query_text: str,
        user_id: Optional[int] = None,
        limit: int = 50
    ) -> List[Task]:
        """Search tasks by title, description, and tags"""
        filters = {}
        if user_id:
            filters["owner_id"] = user_id
        
        return await self.get_multi(
            limit=limit,
            filters=filters,
            search_fields=["title", "description", "tags"],
            search_term=query_text,
            load_relations=["owner", "category"]
        )
    
    async def get_subtasks(self, parent_task_id: int) -> List[Task]:
        """Get subtasks for a parent task"""
        return await self.get_multi(
            filters={"parent_task_id": parent_task_id},
            order_by="created_at",
            load_relations=["owner", "category"]
        )
    
    async def mark_task_completed(self, task_id: int) -> Optional[Task]:
        """Mark task as completed"""
        return await self.update(
            task_id,
            status=TaskStatus.DONE,
            completed_at=datetime.utcnow(),
            progress=100
        )
    
    async def mark_task_in_progress(self, task_id: int) -> Optional[Task]:
        """Mark task as in progress"""
        task = await self.get(task_id)
        update_data = {"status": TaskStatus.IN_PROGRESS}
        
        # Set started_at if not already set
        if task and not task.started_at:
            update_data["started_at"] = datetime.utcnow()
        
        return await self.update(task_id, **update_data)