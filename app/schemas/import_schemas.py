"""Import-related Pydantic schemas."""
from datetime import datetime
from typing import Optional, List
from pydantic import BaseModel, Field
from app.models.enums import ImportState, FileType


class ImportUploadResponse(BaseModel):
    """Response for file upload."""
    id: str
    file_name: str
    file_type: FileType
    state: ImportState
    message: str


class ImportListItem(BaseModel):
    """Import session list item."""
    id: str
    file_name: str
    file_type: FileType
    state: ImportState
    error_count: int
    processed_count: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ImportDetail(BaseModel):
    """Import session detail."""
    id: str
    file_name: str
    file_type: FileType
    state: ImportState
    error_count: int
    processed_count: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ImportErrorItem(BaseModel):
    """Import error item."""
    id: str
    row: Optional[int]
    column: Optional[int]
    message: str
    created_at: datetime

    class Config:
        from_attributes = True


class ImportErrorsResponse(BaseModel):
    """Response for import errors."""
    import_id: str
    total_errors: int
    errors: list[ImportErrorItem]


class ImportStateUpdate(BaseModel):
    """Update import state."""
    state: ImportState
    error_count: Optional[int] = None
    processed_count: Optional[int] = None


class DisciplineCode(BaseModel):
    id: str
    name: str
    control_type: str


class StudentGrade(BaseModel):
    discipline_name: str
    control_type: str
    grade: str
    semester: Optional[int] = None


class Student(BaseModel):
    full_name: str
    grades: List[StudentGrade]


class GroupSheetData(BaseModel):
    faculty: str
    course: str
    semester: str
    group_name: str
    students: List[Student]


class PlanDiscipline(BaseModel):
    department: str
    code_discipline: str
    name_discipline: str
    control_type: str
    semester: str


class PlanData(BaseModel):
    level_of_higher_education: Optional[str] = None
    qualification: Optional[str] = None
    model_of_study: Optional[str] = None
    duration_of_study: Optional[str] = None
    faculty: Optional[str] = None
    department: Optional[str] = None
    field_of_study: Optional[str] = None
    program_profile: Optional[str] = None
    mandatory_disciplines: List[PlanDiscipline]
    practices: List[PlanDiscipline]
    final_exams: List[PlanDiscipline]
