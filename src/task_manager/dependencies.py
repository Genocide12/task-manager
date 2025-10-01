"""
FastAPI dependencies
"""
from typing import AsyncGenerator
from fastapi import Depends
from sqlalchemy.ext.asyncio import AsyncSession

from .database import get_db
from .repositories.user import UserRepository
from .repositories.task import TaskRepository
from .services.user import UserService
from .services.task import TaskService

# Database dependency
async def get_database() -> AsyncGenerator[AsyncSession, None]:
    """Get database session"""
    async for db in get_db():
        yield db

# Repository dependencies
def get_user_repository(db: AsyncSession = Depends(get_database)) -> UserRepository:
    """Get user repository"""
    return UserRepository(db)

def get_task_repository(db: AsyncSession = Depends(get_database)) -> TaskRepository:
    """Get task repository"""
    return TaskRepository(db)

# Service dependencies
def get_user_service(
    user_repo: UserRepository = Depends(get_user_repository)
) -> UserService:
    """Get user service"""
    return UserService(user_repo)

def get_task_service(
    task_repo: TaskRepository = Depends(get_task_repository),
    user_repo: UserRepository = Depends(get_user_repository)
) -> TaskService:
    """Get task service"""
    return TaskService(task_repo, user_repo)