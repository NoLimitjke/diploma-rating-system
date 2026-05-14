"""Discipline repository."""
from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.entities import Discipline, CurriculumDiscipline
from .base import BaseRepository


class DisciplineRepository(BaseRepository[Discipline]):
    """Repository for discipline operations."""

    def __init__(self, session: AsyncSession):
        """Initialize discipline repository."""
        super().__init__(Discipline, session)

    async def get_by_code(self, code: str) -> Optional[Discipline]:
        """Get discipline by code."""
        result = await self.session.execute(
            select(Discipline).where(Discipline.code == code)
        )
        return result.scalar_one_or_none()

    async def get_by_name(self, name: str) -> Optional[Discipline]:
        """Get discipline by name."""
        result = await self.session.execute(
            select(Discipline).where(Discipline.name.ilike(f"%{name}%"))
        )
        return result.scalar_one_or_none()

    async def get_elective(self) -> list[Discipline]:
        """Get all elective disciplines."""
        result = await self.session.execute(
            select(Discipline).where(Discipline.is_elective == True)
        )
        return list(result.scalars().all())

    async def get_optional(self) -> list[Discipline]:
        """Get all optional disciplines."""
        result = await self.session.execute(
            select(Discipline).where(Discipline.is_optional == True)
        )
        return list(result.scalars().all())

    async def get_state_exams(self) -> list[Discipline]:
        """Get all state exam disciplines."""
        result = await self.session.execute(
            select(Discipline).where(Discipline.is_state_exam == True)
        )
        return list(result.scalars().all())

    async def get_vkr(self) -> list[Discipline]:
        """Get all VKR disciplines."""
        result = await self.session.execute(
            select(Discipline).where(Discipline.is_vkr == True)
        )
        return list(result.scalars().all())