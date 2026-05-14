"""Analyze API routes — group selection, semester filtering, red diploma calculation."""
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import select, func
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.models.entities import Group, Student, StudentGrade, Discipline
from app.models.enums import GradeType
from app.repositories.grade_repo import GradeRepository

router = APIRouter(prefix="/api", tags=["analyze"])


@router.get("/groups")
async def list_groups(db: AsyncSession = Depends(get_db)):
    """Get all unique group names."""
    result = await db.execute(select(Group.name).distinct().order_by(Group.name))
    names = [r[0] for r in result.all()]
    return {"groups": names}


@router.get("/groups/{group_name}/semesters")
async def list_group_semesters(group_name: str, db: AsyncSession = Depends(get_db)):
    """Get available semesters for a group."""
    result = await db.execute(select(Group).where(Group.name == group_name))
    group = result.scalars().first()
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")

    result = await db.execute(
        select(func.distinct(StudentGrade.semester))
        .join(Student, StudentGrade.student_id == Student.id)
        .where(Student.group_id == group.id, StudentGrade.semester.isnot(None))
        .order_by(StudentGrade.semester)
    )
    semesters = sorted([r[0] for r in result.all()])
    return {"group_name": group_name, "semesters": semesters}


@router.post("/calculations/analyze")
async def analyze_group(
    body: dict,
    db: AsyncSession = Depends(get_db),
):
    """Analyze group for selected semesters: GPA, red diploma eligibility."""
    group_name = body.get("group_name")
    semesters = body.get("semesters", [])

    if not group_name:
        raise HTTPException(status_code=400, detail="group_name is required")

    result = await db.execute(select(Group).where(Group.name == group_name))
    group = result.scalars().first()
    if not group:
        raise HTTPException(status_code=404, detail="Group not found")

    result = await db.execute(
        select(Student).where(Student.group_id == group.id).order_by(Student.full_name)
    )
    students = result.scalars().all()

    grade_repo = GradeRepository(db)
    student_results = []

    for student in students:
        transcript = await grade_repo.get_final_transcript(student.id)

        if semesters:
            transcript = [t for t in transcript if t["semester"] is None or t["semester"] in semesters]

        grades_detail = []
        total_points = 0
        count = 0
        excellent_count = 0
        has_satisfactory = False
        state_exam_grade = None
        vkr_grade = None

        for entry in transcript:
            grade = entry["grade"]
            name = entry["discipline_name"]
            is_elective = entry["is_elective"]
            is_optional = entry["is_optional"]
            is_state_exam = entry["is_state_exam"]
            is_vkr = entry["is_vkr"]
            sem = entry["semester"]

            grades_detail.append({
                "discipline_name": name,
                "grade": grade.value if grade else None,
                "grade_display": _grade_display(grade),
                "control_type": _control_type_display(is_state_exam, is_vkr, is_elective, is_optional),
                "semester": sem,
            })

            if is_elective or is_optional:
                continue
            if grade in (GradeType.PASS, GradeType.NOT_DEFINED, None):
                continue

            total_points += _grade_numeric(grade)
            count += 1

            if grade == GradeType.EXCELLENT:
                excellent_count += 1
            if grade == GradeType.SATISFACTORY:
                has_satisfactory = True
            if is_state_exam:
                state_exam_grade = grade
            if is_vkr:
                vkr_grade = grade

        gpa = round(total_points / count, 2) if count > 0 else None

        reasons = []
        if gpa is None:
            reasons.append("Нет оценок для расчёта")
        else:
            if gpa < 4.75:
                reasons.append(f"Средний балл {gpa} ниже 4.75")

            if has_satisfactory:
                reasons.append("Есть оценка удовлетворительно")

            excellent_pct = excellent_count / count * 100 if count > 0 else 0
            if excellent_pct < 75:
                reasons.append(f"Доля отличных оценок {excellent_pct:.0f}% ниже 75%")

        if state_exam_grade and state_exam_grade != GradeType.EXCELLENT:
            reasons.append("Государственный экзамен не на отлично")
        if vkr_grade and vkr_grade != GradeType.EXCELLENT:
            reasons.append("ВКР не на отлично")

        is_red = len(reasons) == 0

        student_results.append({
            "student_id": student.id,
            "student_name": student.full_name,
            "student_number": student.student_number,
            "gpa": gpa,
            "is_red_diploma_eligible": is_red,
            "reason": "; ".join(reasons) if reasons else None,
            "grades": grades_detail,
        })

    return {
        "group_name": group_name,
        "semesters": semesters,
        "total_students": len(student_results),
        "red_count": sum(1 for r in student_results if r["is_red_diploma_eligible"]),
        "students": student_results,
    }


def _grade_numeric(grade: GradeType) -> int:
    mapping = {GradeType.EXCELLENT: 5, GradeType.GOOD: 4, GradeType.SATISFACTORY: 3}
    return mapping.get(grade, 0)


def _grade_display(grade: GradeType) -> str:
    mapping = {
        GradeType.EXCELLENT: "Отлично",
        GradeType.GOOD: "Хорошо",
        GradeType.SATISFACTORY: "Удовлетворительно",
        GradeType.PASS: "Зачёт",
        GradeType.NOT_DEFINED: "Н/Д",
    }
    return mapping.get(grade, str(grade.value if grade else ""))


def _control_type_display(is_se: bool, is_vkr: bool, is_el: bool, is_opt: bool) -> str:
    if is_se:
        return "ГИА"
    if is_vkr:
        return "ВКР"
    if is_el:
        return "Электив"
    if is_opt:
        return "Факультатив"
    return "Экзамен/Зачет"
