"""Calculation API routes."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.models.entities import Group, Student, StudentGrade, Discipline, CalculationResult
from app.models.enums import GradeType
from app.services.diploma_calculation import GPACalculator, QualificationEngine, ExplanationGenerator

router = APIRouter(prefix="/calculations", tags=["calculations"])

gpa_calculator = GPACalculator()
qualification_engine = QualificationEngine()
explanation_generator = ExplanationGenerator()


@router.post("/run/{group_id}")
async def run_calculation(
    group_id: str,
    import_session_id: str = None,
    db: AsyncSession = Depends(get_db),
):
    """Run diploma qualification calculation for a group."""
    result = await db.execute(select(Group).where(Group.id == group_id))
    group = result.scalar_one_or_none()
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")

    result = await db.execute(select(Student).where(Student.group_id == group_id))
    students = list(result.scalars().all())

    if not students:
        raise HTTPException(status_code=400, detail="No students in group")

    calculation_results = []
    for student in students:
        grade_result = await calculate_student_diploma(db, student.id)
        calculation_results.append(grade_result)

    return {
        "group_id": group_id,
        "message": f"Calculated {len(calculation_results)} students",
    }


@router.get("/results/{group_name}")
async def get_calculation_results(
    group_name: str,
    db: AsyncSession = Depends(get_db),
):
    """Get calculation results for a group."""
    # Try to find by name first
    result = await db.execute(select(Group).where(Group.name == group_name))
    group = result.scalar_one_or_none()
    
    # If not found by name, try by ID
    if not group:
        result = await db.execute(select(Group).where(Group.id == group_name))
        group = result.scalar_one_or_none()
    
    # Fallback to last created group
    if not group:
        result = await db.execute(
            select(Group).order_by(Group.created_at.desc()).limit(1)
        )
        group = result.scalar_one_or_none()
        
        if not group:
            all_groups = await db.execute(select(Group).limit(1))
            groups = list(all_groups.scalars().all())
            
            if groups:
                group = groups[0]
            else:
                raise HTTPException(status_code=404, detail="No groups found. Please import student data first.")
    
    group_id = group.id

    result = await db.execute(select(Student).where(Student.group_id == group_id))
    students = list(result.scalars().all())

    results = []
    qualified_count = 0

    for student in students:
        calc_result = await calculate_student_diploma(db, student.id)
        results.append(calc_result)
        if calc_result["qualified"]:
            qualified_count += 1

    return {
        "group_id": group.id,
        "group_name": group.name,
        "total_students": len(students),
        "qualified_count": qualified_count,
        "results": results,
    }


async def calculate_student_diploma(db: AsyncSession, student_id: str) -> dict:
    """Calculate diploma qualification for a student."""
    result = await db.execute(select(Student).where(Student.id == student_id))
    student = result.scalar_one_or_none()

    result = await db.execute(select(StudentGrade).where(StudentGrade.student_id == student_id))
    grades = list(result.scalars().all())

    grades_data = []
    state_exam_grade = None
    vkr_grade = None

    for grade in grades:
        result = await db.execute(select(Discipline).where(Discipline.id == grade.discipline_id))
        discipline = result.scalar_one_or_none()

        if not discipline:
            continue

        is_state_exam = discipline.is_state_exam
        is_vkr = discipline.is_vkr
        is_elective = discipline.is_elective
        is_optional = discipline.is_optional

        grades_data.append({
            "grade": grade.grade,
            "discipline_name": discipline.name,
            "is_elective": is_elective,
            "is_optional": is_optional,
        })

        if is_state_exam and grade.grade in [GradeType.EXCELLENT, GradeType.GOOD, GradeType.SATISFACTORY]:
            state_exam_grade = grade.grade
        if is_vkr and grade.grade in [GradeType.EXCELLENT, GradeType.GOOD, GradeType.SATISFACTORY]:
            vkr_grade = grade.grade

    gpa_details = gpa_calculator.calculate_with_details(grades_data)
    gpa = gpa_details["gpa"]

    qualified, reasons = qualification_engine.check_qualification(
        gpa=gpa,
        grades=grades_data,
        state_exam_grade=state_exam_grade,
        vkr_grade=vkr_grade,
    )

    explanation = explanation_generator.generate(
        student_name=student.full_name,
        qualified=qualified,
        gpa=gpa or 0.0,
        reasons=reasons,
        state_exam_grade=state_exam_grade,
        vkr_grade=vkr_grade,
    )

    calc_result = CalculationResult(
        student_id=student_id,
        gpa=gpa or 0.0,
        qualified=qualified,
        reasons=str(reasons),
        state_exam_grade=state_exam_grade,
        vkr_grade=vkr_grade,
    )
    db.add(calc_result)
    await db.flush()

    return {
        "student_id": student.id,
        "student_name": student.full_name,
        "student_number": student.student_number,
        "gpa": gpa,
        "qualified": qualified,
        "reasons": reasons,
        "state_exam_grade": state_exam_grade.value if state_exam_grade else None,
        "vkr_grade": vkr_grade.value if vkr_grade else None,
    }