"""Base repository for database operations."""
from typing import TypeVar, Generic, Optional, Type, Any
from sqlalchemy import select, delete, update
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import DeclarativeMeta

ModelType = TypeVar("ModelType")


class BaseRepository(Generic[ModelType]):
    """Base async repository."""

    def __init__(self, model: Type[ModelType], session: AsyncSession):
        """Initialize repository."""
        self.model = model
        self.session = session

    async def get(self, id: str) -> Optional[ModelType]:
        """Get entity by ID."""
        result = await self.session.execute(
            select(self.model).where(self.model.id == id)
        )
        return result.scalar_one_or_none()

    async def get_all(self, skip: int = 0, limit: int = 100) -> list[ModelType]:
        """Get all entities."""
        result = await self.session.execute(
            select(self.model).offset(skip).limit(limit)
        )
        return list(result.scalars().all())

    async def create(self, **kwargs) -> ModelType:
        """Create new entity."""
        entity = self.model(**kwargs)
        self.session.add(entity)
        await self.session.flush()
        await self.session.refresh(entity)
        return entity

    async def update(self, id: str, **kwargs) -> Optional[ModelType]:
        """Update entity."""
        entity = await self.get(id)
        if entity:
            for key, value in kwargs.items():
                setattr(entity, key, value)
            await self.session.flush()
            await self.session.refresh(entity)
        return entity

    async def delete(self, id: str) -> bool:
        """Delete entity."""
        entity = await self.get(id)
        if entity:
            await self.session.delete(entity)
            await self.session.flush()
            return True
        return False

    async def count(self) -> int:
        """Count entities."""
        result = await self.session.execute(select(self.model))
        return len(list(result.scalars().all()))