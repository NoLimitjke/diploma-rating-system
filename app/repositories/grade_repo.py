"""Grade repository."""
from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.entities import StudentGrade, Discipline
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

    async def get_by_student_discipline_semester(
        self,
        student_id: str,
        discipline_id: str,
        semester: Optional[int],
    ) -> Optional[StudentGrade]:
        """Get grade by student, discipline and semester."""
        query = select(StudentGrade).where(
            StudentGrade.student_id == student_id,
            StudentGrade.discipline_id == discipline_id,
        )
        if semester is not None:
            query = query.where(StudentGrade.semester == semester)
        result = await self.session.execute(query)
        return result.scalars().first()

    async def get_final_transcript(self, student_id: str) -> list[dict]:
        """Get final transcript - collapse multi-semester disciplines, keep latest grade per name."""
        result = await self.session.execute(
            select(StudentGrade, Discipline.name, Discipline.is_elective, Discipline.is_optional,
                   Discipline.is_state_exam, Discipline.is_vkr)
            .join(Discipline, StudentGrade.discipline_id == Discipline.id)
            .where(StudentGrade.student_id == student_id)
            .order_by(Discipline.name, StudentGrade.semester.desc().nulls_last())
        )
        rows = result.all()
        seen = {}
        for sg, dname, is_elective, is_optional, is_se, is_vkr in rows:
            if dname not in seen:
                seen[dname] = {
                    "grade": sg.grade,
                    "discipline_name": dname,
                    "is_elective": is_elective,
                    "is_optional": is_optional,
                    "is_state_exam": is_se,
                    "is_vkr": is_vkr,
                    "semester": sg.semester,
                }
        return list(seen.values())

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