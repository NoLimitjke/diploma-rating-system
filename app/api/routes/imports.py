"""Import API routes."""
import io
import logging
from typing import Optional
from starlette.concurrency import run_in_threadpool
from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from app.core.database import get_db
from app.models.enums import ImportState, FileType, GradeType
from app.repositories.import_repo import ImportRepository
from app.services.validation.file_validator import FileValidator
from app.services.excel_parser.parsers import GroupExcelParser, PlanExcelParser
from app.services.excel_parser.import_manager import ImportManager
from app.services.excel_parser.normalization import normalize_grade, grade_to_numeric

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/imports", tags=["imports"])

file_validator = FileValidator()


@router.post("/upload")
async def upload_file(
    file: UploadFile = File(...),
    db: AsyncSession = Depends(get_db),
):
    """Upload Excel file for import."""
    content = await file.read()
    file_size = len(content)

    is_valid, error_msg = file_validator.validate(file.filename, file_size)
    if not is_valid:
        raise HTTPException(status_code=400, detail=error_msg)

    file_type = determine_file_type(file.filename)

    import_repo = ImportRepository(db)
    import_session = await import_repo.create(
        file_name=file.filename,
        file_type=file_type,
        state=ImportState.UPLOADED,
    )

    try:
        await import_repo.update_state(import_session.id, ImportState.PARSING)

        group_name = None
        if file_type == FileType.GRADES:
            parser = GroupExcelParser(io.BytesIO(content))
            parsed = await run_in_threadpool(parser.parse)
            group_name = parsed.group_name
            manager = ImportManager(db)
            result = await manager.save_group_sheet(parsed, import_session.id)
            message = f"Загружено {result['student_count']} студентов, {result['grade_count']} оценок"
        elif file_type == FileType.CURRICULUM:
            parser = PlanExcelParser(io.BytesIO(content))
            parsed = await run_in_threadpool(parser.parse)
            manager = ImportManager(db)
            result = await manager.save_plan(parsed, import_session.id)
            message = f"Загружено {result['discipline_count']} дисциплин"
        else:
            result = {}
            message = "Файл загружен без обработки данных"

        await import_repo.update_state(
            import_session.id,
            ImportState.COMPLETED,
            processed_count=result.get('student_count') or result.get('discipline_count') or 0,
        )
        await db.commit()

        return {
            "id": import_session.id,
            "file_name": import_session.file_name,
            "file_type": import_session.file_type.value,
            "state": import_session.state.value,
            "message": message,
            "group_name": group_name,
        }
    except HTTPException:
        await db.rollback()
        raise
    except (ValueError, KeyError, IndexError, AttributeError) as e:
        await db.rollback()
        await import_repo.update_state(import_session.id, ImportState.FAILED)
        await import_repo.add_error(import_session.id, None, None, str(e))
        raise HTTPException(
            status_code=422,
            detail=f"Ошибка парсинга: структура Excel не соответствует ожидаемой. {str(e)}",
        )
    except Exception as e:
        await db.rollback()
        logger.exception("Unexpected error during import")
        raise HTTPException(status_code=500, detail=str(e))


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
