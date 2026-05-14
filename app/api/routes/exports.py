"""Export API routes."""
from fastapi import APIRouter, Depends, HTTPException
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.models.entities import Group, Student
from app.services.export import ExcelExporter
from app.api.routes.calculations import calculate_student_diploma

router = APIRouter(prefix="/exports", tags=["exports"])
exporter = ExcelExporter()


@router.get("/red-diploma/{group_id}")
async def export_red_diploma(
    group_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Export red diploma report for a group."""
    result = await db.execute(select(Group).where(Group.id == group_id))
    group = result.scalar_one_or_none()
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")

    result = await db.execute(select(Student).where(Student.group_id == group_id))
    students = list(result.scalars().all())

    results = []
    for student in students:
        calc_result = await calculate_student_diploma(db, student.id)
        results.append(calc_result)

    excel_data = exporter.export(group.name, results)

    return StreamingResponse(
        iter([excel_data]),
        media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        headers={
            "Content-Disposition": f"attachment; filename=red_diploma_{group.name}.xlsx",
        },
    )