"""Grade repository."""
from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.entities import StudentGrade
from .base import BaseRepository


class GradeRepository(BaseRepository[StudentGrade]):
    """Repository for student grade operations."""

    def __init__(self, session: AsyncSession):
        """Initialize grade repository."""
        super().__init__(StudentGrade, session)

    async def get_by_student(self, student_id: str) -> list[StudentGrade]:
        """Get all grades for student."""
        result = await self.session.execute(
            select(StudentGrade).where(StudentGrade.student_id == student_id)
        )
        return list(result.scalars().all())

    async def get_by_student_and_discipline(
        self,
        student_id: str,
        discipline_id: str,
    ) -> Optional[StudentGrade]:
        """Get grade by student and discipline."""
        result = await self.session.execute(
            select(StudentGrade).where(
                StudentGrade.student_id == student_id,
                StudentGrade.discipline_id == discipline_id,
            )
        )
        return result.scalar_one_or_none()

    async def get_by_import_session(
        self,
        import_session_id: str,
    ) -> list[StudentGrade]:
        """Get all grades from import session."""
        result = await self.session.execute(
            select(StudentGrade).where(
                StudentGrade.import_session_id == import_session_id
            )
        )
        return list(result.scalars().all())

    async def delete_by_student(self, student_id: str) -> int:
        """Delete all grades for student."""
        result = await self.session.execute(
            select(StudentGrade).where(StudentGrade.student_id == student_id)
        )
        grades = list(result.scalars().all())
        count = len(grades)
        for grade in grades:
            await self.session.delete(grade)
        await self.session.flush()
        return count