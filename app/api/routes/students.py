"""Student API routes."""
from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.models.entities import Student, Group
from app.repositories.student_repo import StudentRepository

router = APIRouter(prefix="/students", tags=["students"])


@router.get("")
async def list_students(
    group_id: Optional[str] = None,
    skip: int = 0,
    limit: int = 20,
    db: AsyncSession = Depends(get_db),
):
    """List students."""
    if group_id:
        result = await db.execute(
            select(Student)
            .where(Student.group_id == group_id)
            .offset(skip)
            .limit(limit)
        )
    else:
        result = await db.execute(
            select(Student).offset(skip).limit(limit)
        )
    students = list(result.scalars().all())

    total_result = await db.execute(select(Student))
    total = len(list(total_result.scalars().all()))

    return {
        "total": total,
        "items": [
            {
                "id": s.id,
                "full_name": s.full_name,
                "student_number": s.student_number,
                "group_id": s.group_id,
                "created_at": s.created_at.isoformat(),
            }
            for s in students
        ],
    }


@router.get("/{student_id}")
async def get_student(
    student_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Get student details."""
    result = await db.execute(select(Student).where(Student.id == student_id))
    student = result.scalar_one_or_none()
    if not student:
        raise HTTPException(status_code=404, detail="Student not found")

    result = await db.execute(select(Group).where(Group.id == student.group_id))
    group = result.scalar_one_or_none()

    return {
        "id": student.id,
        "full_name": student.full_name,
        "student_number": student.student_number,
        "group_id": student.group_id,
        "group_name": group.name if group else None,
        "created_at": student.created_at.isoformat(),
    }