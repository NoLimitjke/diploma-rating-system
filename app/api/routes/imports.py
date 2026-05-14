"""Import API routes."""
import os
import uuid
import logging
from datetime import datetime
from typing import Optional
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, status

logger = logging.getLogger(__name__)
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from app.core.database import get_db
from app.models.entities import ImportSession, Student, Discipline, StudentGrade, Group, Faculty, Program, Curriculum
from app.models.enums import ImportState, FileType, GradeType, DegreeType
from app.repositories.import_repo import ImportRepository
from app.services.validation.file_validator import FileValidator
from app.services.excel_parser import GradesParser, CurriculumParser, StudentRegistryParser
from app.services.excel_parser.normalization import normalize_grade, grade_to_numeric

router = APIRouter(prefix="/imports", tags=["imports"])

file_validator = FileValidator()


@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
):
    """Upload Excel file for import."""
    file_size = 0
    content = await file.read()
    file_size = len(content)

    print(f"File: {file.filename}, Size: {file_size}")

    is_valid, error_msg = file_validator.validate(file.filename, file_size)
    if not is_valid:
        print(f"Validation failed: {error_msg}")
        raise HTTPException(status_code=400, detail=error_msg)

    temp_path = f"/tmp/{uuid.uuid4()}_{file.filename}"
    with open(temp_path, "wb") as f:
        f.write(content)

    try:
        file_type = determine_file_type(file.filename)

        import_repo = ImportRepository(db)
        import_session = await import_repo.create(
            file_name=file.filename,
            file_type=file_type,
            state=ImportState.UPLOADED,
        )

        result = await process_import(temp_path, file_type, import_session.id, db)

        await db.commit()

        return {
            "id": import_session.id,
            "file_name": import_session.file_name,
            "file_type": import_session.file_type.value,
            "state": import_session.state.value,
            "message": f"Загружено {result.get('student_count', 0)} студентов",
        }
    except Exception as e:
        await db.rollback()
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)


@router.get("")
async def list_imports(
    skip: int = 0,
    limit: int = 20,
    db: AsyncSession = Depends(get_db),
):
    """List all import sessions."""
    import_repo = ImportRepository(db)
    imports = await import_repo.get_all(skip=skip, limit=limit)
    return {
        "total": len(imports),
        "items": [
            {
                "id": i.id,
                "file_name": i.file_name,
                "file_type": i.file_type.value,
                "state": i.state.value,
                "error_count": i.error_count,
                "processed_count": i.processed_count,
                "created_at": i.created_at.isoformat(),
                "updated_at": i.updated_at.isoformat(),
            }
            for i in imports
        ],
    }


@router.get("/{import_id}")
async def get_import(
    import_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Get import session details."""
    import_repo = ImportRepository(db)
    import_session = await import_repo.get(import_id)
    if not import_session:
        raise HTTPException(status_code=404, detail="Import not found")
    return {
        "id": import_session.id,
        "file_name": import_session.file_name,
        "file_type": import_session.file_type.value,
        "state": import_session.state.value,
        "error_count": import_session.error_count,
        "processed_count": import_session.processed_count,
        "created_at": import_session.created_at.isoformat(),
        "updated_at": import_session.updated_at.isoformat(),
    }


@router.get("/{import_id}/errors")
async def get_import_errors(
    import_id: str,
    db: AsyncSession = Depends(get_db),
):
    """Get import errors."""
    import_repo = ImportRepository(db)
    import_session = await import_repo.get(import_id)
    if not import_session:
        raise HTTPException(status_code=404, detail="Import not found")
    errors = await import_repo.get_errors(import_id)
    return {
        "import_id": import_id,
        "total_errors": len(errors),
        "errors": [
            {
                "id": e.id,
                "row": e.row,
                "column": e.column,
                "message": e.message,
                "created_at": e.created_at.isoformat(),
            }
            for e in errors
        ],
    }


def determine_file_type(filename: str) -> FileType:
    """Determine file type from filename."""
    filename_lower = filename.lower()
    if "план" in filename_lower or "учебн" in filename_lower or "curriculum" in filename_lower:
        return FileType.CURRICULUM
    elif "группа" in filename_lower or "успеваемост" in filename_lower:
        return FileType.GRADES
    else:
        return FileType.STUDENT_LIST


def grade_string_to_grade_type(grade_str: str) -> GradeType:
    """Convert grade string to GradeType enum."""
    grade = normalize_grade(grade_str)
    if grade == "отл":
        return GradeType.EXCELLENT
    elif grade == "хор":
        return GradeType.GOOD
    elif grade == "уд":
        return GradeType.SATISFACTORY
    elif grade == "зчт":
        return GradeType.PASS
    else:
        return GradeType.NOT_DEFINED


async def process_import(
    file_path: str,
    file_type: FileType,
    import_id: str,
    db: AsyncSession,
) -> dict:
    """Process imported file."""
    import_repo = ImportRepository(db)
    await import_repo.update_state(import_id, ImportState.PARSING)

    try:
        if file_type == FileType.GRADES:
            parser = GradesParser(file_path)
        elif file_type == FileType.CURRICULUM:
            parser = CurriculumParser(file_path)
        else:
            parser = StudentRegistryParser(file_path)

        result = parser.parse()
        
        print(f"DEBUG: Parsed result - students: {len(result.get('students', []))}, disciplines: {len(result.get('disciplines', []))}")
        if result.get('students'):
            print(f"DEBUG: First student: {result['students'][0]}")
        if result.get('group_name'):
            print(f"DEBUG: Group name: {result['group_name']}")

        if file_type == FileType.GRADES:
            student_count = await save_grades_data(result, import_id, db)
        elif file_type == FileType.CURRICULUM:
            student_count = await save_curriculum_data(result, import_id, db)
        else:
            student_count = 0

        await import_repo.update_state(import_id, ImportState.COMPLETED, processed_count=student_count)

        return {"student_count": student_count}
    except Exception as e:
        await import_repo.update_state(import_id, ImportState.FAILED)
        await import_repo.add_error(import_id, None, None, str(e))
        raise


async def save_grades_data(data: dict, import_session_id: str, db: AsyncSession) -> int:
    """Save grades data to database."""
    group_name = data.get("group_name") or "АСУ-22-1Б"
    
    result = await db.execute(select(Group).where(Group.name == group_name))
    group = result.scalar_one_or_none()
    
    if not group:
        result = await db.execute(select(Faculty).where(Faculty.code == "DF"))
        faculty = result.scalar_one_or_none()
        
        if not faculty:
            faculty = Faculty(name="Default Faculty", code="DF")
            db.add(faculty)
            await db.flush()
        
        result = await db.execute(select(Program).where(Program.code == "DP"))
        program = result.scalar_one_or_none()
        
        if not program:
            program = Program(name="Default Program", code="DP", degree_type=DegreeType.BACHELOR, faculty_id=faculty.id)
            db.add(program)
            await db.flush()
        
        group = Group(name=group_name, program_id=program.id, enrollment_year=2024)
        db.add(group)
        await db.flush()

    disciplines_map = {}
# Создаём карту соответствия номеров дисциплин из учебного плана
    curriculum_disc_by_number = {}
    for disc in data.get("disciplines", []):
        disc_name = disc.get("name", "Unknown")
        disc_number = disc.get("number")
        disc_code = disc.get("code", "")
        
        # Пытаемся извлечь номер из кода (Б1.Б.01 -> 1, Б1.Б.02 -> 2)
        match_num = None
        import re
        code_match = re.search(r'(\d+)$', disc_code)
        if code_match:
            match_num = int(code_match.group(1))
        
        # Также пробуем по названию - ищем первое число в названии
        if not match_num:
            name_match = re.search(r'^(\d+)', disc_name)
            if name_match:
                match_num = int(name_match.group(1))
        
        # Ищем существующую дисциплину по названию
        result = await db.execute(select(Discipline).where(Discipline.name == disc_name))
        discipline = result.scalar_one_or_none()
        
        if not discipline:
            is_elective = "электив" in disc_name.lower() or "по выбору" in disc_name.lower()
            is_state_exam = False  # Госэкзамен определяется только если есть реальные данные
            is_vkr = False  # ВКР определяется только если есть реальные данные
            
            discipline = Discipline(
                name=disc_name,
                code=disc.get("code"),
                semester=disc.get("semester", 1),
                is_elective=is_elective,
                is_optional=False,
                is_state_exam=is_state_exam,
                is_vkr=is_vkr,
            )
            db.add(discipline)
            await db.flush()
        else:
            is_elective = "электив" in disc_name.lower() or "по выбору" in disc_name.lower() or discipline.is_elective
            is_state_exam = discipline.is_state_exam
            is_vkr = discipline.is_vkr
            
            if discipline.is_elective != is_elective:
                discipline.is_elective = is_elective
                await db.flush()
        
        # Маппим по номеру из файла оценок
        if disc_number:
            disciplines_map[disc_number] = discipline.id
        # Маппим по номеру из кода curriculum (Б1.Б.01 -> 1)
        if match_num:
            curriculum_disc_by_number[match_num] = discipline.id
            # Также создаём обратный маппинг для поиска по названию из curriculum
            if disc_name and "зачет" not in disc_name.lower() and "экзамен" not in disc_name.lower():
                # Сохраняем название для поиска
                pass

    # После обработки дисциплин, построим маппинг по кодам из уже существующих дисциплин в базе
    existing_discs = await db.execute(select(Discipline))
    for disc in existing_discs.scalars().all():
        if disc.code:
            match = re.search(r'(\d+)$', disc.code)
            if match:
                num = int(match.group(1))
                if num not in curriculum_disc_by_number:
                    curriculum_disc_by_number[num] = disc.id
                # Также маппим по названию (без "зачет", "экзамен")
                clean_name = disc.name
                for prefix in ["зачет ", "экзамен ", "диф.зачет "]:
                    if disc.name.startswith(prefix):
                        clean_name = disc.name[len(prefix):]
                        break
                if clean_name and clean_name != disc.name:
                    pass  # Можно использовать для дополнительного маппинга

    student_count = 0
    for student_data in data.get("students", []):
        result = await db.execute(
            select(Student).where(
                Student.student_number == str(student_data.get("student_number")),
                Student.group_id == group.id
            )
        )
        student = result.scalar_one_or_none()
        
        if not student:
            student = Student(
                full_name=student_data.get("full_name", "Unknown"),
                student_number=str(student_data.get("student_number")),
                group_id=group.id,
            )
            db.add(student)
            await db.flush()

        grades_data = student_data.get("grades", {})
        
        # Получаем все дисциплины по порядку: semester, затем code (Б1.Б.01, Б1.Б.02)
        all_discs_result = await db.execute(
            select(Discipline).order_by(Discipline.semester, Discipline.code)
        )
        all_discs = list(all_discs_result.scalars().all())
        
        # Фильтруем - оставляем только обычные дисциплины (без зачётов)
        # Но диф.зачёты и семестровые экзамены включаем
        exam_discs = [
            d for d in all_discs 
            if not d.name.lower().startswith('зачет')
        ]
        
        logger.info(f"Total exam disciplines: {len(exam_discs)}, Student grades: {len(grades_data)}")
        
        logger.info(f"Mapping: {len(exam_discs)} exam disciplines for {len(grades_data)} student grades")
        
        for disc_number, grade_info in grades_data.items():
            # disc_number - это номер предмета из файла (1, 2, 3...)
            # Маппим по порядку: предмет 1 -> первая дисциплина без зачёта
            idx = disc_number - 1
            if idx < len(exam_discs):
                discipline_id = exam_discs[idx].id
            else:
                # Если нет столько дисциплин, создаём новую
                disc_name = f"Дисциплина {disc_number}"
                new_disc = Discipline(name=disc_name, code=f"UNK.{disc_number}", semester=1)
                db.add(new_disc)
                await db.flush()
                discipline_id = new_disc.id
                
            grade_str = grade_info.get("value")
            grade_type = grade_string_to_grade_type(grade_str)
            grade_value = grade_to_numeric(grade_str)
            
            existing_grade = await db.execute(
                select(StudentGrade).where(
                    StudentGrade.student_id == student.id,
                    StudentGrade.discipline_id == discipline_id
                )
            )
            if not existing_grade.scalar_one_or_none():
                grade = StudentGrade(
                    student_id=student.id,
                    discipline_id=discipline_id,
                    import_session_id=import_session_id,
                    grade=grade_type,
                    grade_value=grade_value,
                )
                db.add(grade)
        
        student_count += 1

    return student_count


async def save_curriculum_data(data: dict, import_session_id: str, db: AsyncSession) -> int:
    """Save curriculum data to database."""
    disc_count = 0
    
    for disc_data in data.get("disciplines", []):
        disc_name = disc_data.get("name")
        if not disc_name:
            continue
            
        result = await db.execute(select(Discipline).where(Discipline.name == disc_name))
        discipline = result.scalar_one_or_none()
        
        if not discipline:
            discipline = Discipline(
                name=disc_name,
                code=disc_data.get("code"),
                semester=disc_data.get("semester", 1),
                is_elective=disc_data.get("is_elective", False),
                is_optional=disc_data.get("is_optional", False),
                is_state_exam="экзамен" in disc_name.lower() or "гия" in disc_name.lower(),
                is_vkr="вкр" in disc_name.lower() or "выпускн" in disc_name.lower(),
            )
            db.add(discipline)
            await db.flush()
            disc_count += 1
    
    return disc_count