"""
Base repository with generic CRUD operations and advanced querying
"""
from typing import TypeVar, Generic, List, Optional, Dict, Any, Union, Type
from sqlalchemy import select, update, delete, func, and_, or_, desc, asc
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload, joinedload
from sqlalchemy.sql import Select

from ..models.base import Base

ModelType = TypeVar("ModelType", bound=Base)

class BaseRepository(Generic[ModelType]):
    """Base repository with comprehensive CRUD operations"""
    
    def __init__(self, model: Type[ModelType], db: AsyncSession):
        self.model = model
        self.db = db
    
    async def get(self, id: int, load_relations: List[str] = None) -> Optional[ModelType]:
        """Get entity by ID with optional relation loading"""
        query = select(self.model).where(self.model.id == id)
        
        if load_relations:
            for relation in load_relations:
                query = query.options(selectinload(getattr(self.model, relation)))
        
        result = await self.db.execute(query)
        return result.scalar_one_or_none()
    
    async def get_by_field(
        self, 
        field_name: str, 
        field_value: Any,
        load_relations: List[str] = None
    ) -> Optional[ModelType]:
        """Get entity by any field"""
        query = select(self.model).where(getattr(self.model, field_name) == field_value)
        
        if load_relations:
            for relation in load_relations:
                query = query.options(selectinload(getattr(self.model, relation)))
        
        result = await self.db.execute(query)
        return result.scalar_one_or_none()
    
    async def get_multi(
        self, 
        skip: int = 0, 
        limit: int = 100,
        filters: Dict[str, Any] = None,
        search_fields: List[str] = None,
        search_term: str = None,
        order_by: str = "id",
        order_dir: str = "asc",
        load_relations: List[str] = None
    ) -> List[ModelType]:
        """Get multiple entities with advanced filtering and search"""
        query = select(self.model)
        
        # Apply filters
        if filters:
            conditions = []
            for field, value in filters.items():
                if hasattr(self.model, field) and value is not None:
                    if isinstance(value, list):
                        conditions.append(getattr(self.model, field).in_(value))
                    elif isinstance(value, dict):
                        # Range queries like {"gte": 10, "lte": 100}
                        field_attr = getattr(self.model, field)
                        if "gte" in value:
                            conditions.append(field_attr >= value["gte"])
                        if "lte" in value:
                            conditions.append(field_attr <= value["lte"])
                        if "gt" in value:
                            conditions.append(field_attr > value["gt"])
                        if "lt" in value:
                            conditions.append(field_attr < value["lt"])
                    else:
                        conditions.append(getattr(self.model, field) == value)
            
            if conditions:
                query = query.where(and_(*conditions))
        
        # Apply search
        if search_term and search_fields:
            search_conditions = []
            for field in search_fields:
                if hasattr(self.model, field):
                    search_conditions.append(
                        getattr(self.model, field).ilike(f"%{search_term}%")
                    )
            
            if search_conditions:
                query = query.where(or_(*search_conditions))
        
        # Apply ordering
        if hasattr(self.model, order_by):
            order_field = getattr(self.model, order_by)
            if order_dir.lower() == "desc":
                query = query.order_by(desc(order_field))
            else:
                query = query.order_by(asc(order_field))
        
        # Load relations
        if load_relations:
            for relation in load_relations:
                query = query.options(selectinload(getattr(self.model, relation)))
        
        # Apply pagination
        query = query.offset(skip).limit(limit)
        
        result = await self.db.execute(query)
        return list(result.scalars().all())
    
    async def count(
        self, 
        filters: Dict[str, Any] = None,
        search_fields: List[str] = None,
        search_term: str = None
    ) -> int:
        """Count entities with filters and search"""
        query = select(func.count(self.model.id))
        
        # Apply filters (same logic as get_multi)
        if filters:
            conditions = []
            for field, value in filters.items():
                if hasattr(self.model, field) and value is not None:
                    if isinstance(value, list):
                        conditions.append(getattr(self.model, field).in_(value))
                    else:
                        conditions.append(getattr(self.model, field) == value)
            
            if conditions:
                query = query.where(and_(*conditions))
        
        # Apply search
        if search_term and search_fields:
            search_conditions = []
            for field in search_fields:
                if hasattr(self.model, field):
                    search_conditions.append(
                        getattr(self.model, field).ilike(f"%{search_term}%")
                    )
            
            if search_conditions:
                query = query.where(or_(*search_conditions))
        
        result = await self.db.execute(query)
        return result.scalar() or 0
    
    async def create(self, **data) -> ModelType:
        """Create new entity"""
        obj = self.model(**data)
        self.db.add(obj)
        await self.db.commit()
        await self.db.refresh(obj)
        return obj
    
    async def create_many(self, objects_data: List[Dict[str, Any]]) -> List[ModelType]:
        """Create multiple entities"""
        objects = [self.model(**data) for data in objects_data]
        self.db.add_all(objects)
        await self.db.commit()
        
        for obj in objects:
            await self.db.refresh(obj)
        
        return objects
    
    async def update(self, id: int, **data) -> Optional[ModelType]:
        """Update entity by ID"""
        # Remove None values
        update_data = {k: v for k, v in data.items() if v is not None}
        
        if not update_data:
            return await self.get(id)
        
        result = await self.db.execute(
            update(self.model)
            .where(self.model.id == id)
            .values(**update_data)
            .returning(self.model)
        )
        await self.db.commit()
        return result.scalar_one_or_none()
    
    async def update_many(
        self, 
        filters: Dict[str, Any], 
        **data
    ) -> int:
        """Update multiple entities"""
        query = update(self.model)
        
        # Apply filters
        conditions = []
        for field, value in filters.items():
            if hasattr(self.model, field) and value is not None:
                conditions.append(getattr(self.model, field) == value)
        
        if conditions:
            query = query.where(and_(*conditions))
        
        # Remove None values from update data
        update_data = {k: v for k, v in data.items() if v is not None}
        
        if not update_data:
            return 0
        
        result = await self.db.execute(query.values(**update_data))
        await self.db.commit()
        return result.rowcount
    
    async def delete(self, id: int) -> bool:
        """Delete entity by ID"""
        result = await self.db.execute(
            delete(self.model).where(self.model.id == id)
        )
        await self.db.commit()
        return result.rowcount > 0
    
    async def delete_many(self, filters: Dict[str, Any]) -> int:
        """Delete multiple entities"""
        query = delete(self.model)
        
        # Apply filters
        conditions = []
        for field, value in filters.items():
            if hasattr(self.model, field) and value is not None:
                if isinstance(value, list):
                    conditions.append(getattr(self.model, field).in_(value))
                else:
                    conditions.append(getattr(self.model, field) == value)
        
        if not conditions:
            return 0  # Safety: don't delete all records without filters
        
        query = query.where(and_(*conditions))
        result = await self.db.execute(query)
        await self.db.commit()
        return result.rowcount
    
    async def exists(self, **filters) -> bool:
        """Check if entity exists"""
        query = select(func.count(self.model.id))
        
        conditions = []
        for field, value in filters.items():
            if hasattr(self.model, field):
                conditions.append(getattr(self.model, field) == value)
        
        if conditions:
            query = query.where(and_(*conditions))
        
        result = await self.db.execute(query)
        count = result.scalar() or 0
        return count > 0
    
    async def get_or_create(self, defaults: Dict[str, Any] = None, **kwargs) -> tuple[ModelType, bool]:
        """Get existing entity or create new one"""
        obj = await self.get_by_fields(**kwargs)
        
        if obj:
            return obj, False
        
        # Create new object
        create_data = kwargs.copy()
        if defaults:
            create_data.update(defaults)
        
        obj = await self.create(**create_data)
        return obj, True
    
    async def get_by_fields(self, **filters) -> Optional[ModelType]:
        """Get entity by multiple fields"""
        query = select(self.model)
        
        conditions = []
        for field, value in filters.items():
            if hasattr(self.model, field):
                conditions.append(getattr(self.model, field) == value)
        
        if conditions:
            query = query.where(and_(*conditions))
        
        result = await self.db.execute(query)
        return result.scalar_one_or_none()