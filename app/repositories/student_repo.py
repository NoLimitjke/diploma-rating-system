"""Student repository."""
from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.entities import Student, Group
from .base import BaseRepository


class StudentRepository(BaseRepository[Student]):
    """Repository for student operations."""

    def __init__(self, session: AsyncSession):
        """Initialize student repository."""
        super().__init__(Student, session)

    async def get_by_group(self, group_id: str) -> list[Student]:
        """Get all students in group."""
        result = await self.session.execute(
            select(Student).where(Student.group_id == group_id)
        )
        return list(result.scalars().all())

    async def get_by_number_and_group(
        self,
        student_number: str,
        group_id: str,
    ) -> Optional[Student]:
        """Get student by number and group."""
        result = await self.session.execute(
            select(Student).where(
                Student.student_number == student_number,
                Student.group_id == group_id,
            )
        )
        return result.scalar_one_or_none()

    async def search(self, query: str, limit: int = 20) -> list[Student]:
        """Search students by name."""
        result = await self.session.execute(
            select(Student)
            .where(Student.full_name.ilike(f"%{query}%"))
            .limit(limit)
        )
        return list(result.scalars().all())