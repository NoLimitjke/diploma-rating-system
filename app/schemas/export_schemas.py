"""Export-related Pydantic schemas."""
from pydantic import BaseModel
from app.models.enums import GradeType


class ExportRow(BaseModel):
    """Export row schema."""
    student_name: str
    gpa: float
    qualification_status: str
    rejection_reasons: str
    state_exam_grade: str
    vkr_grade: str


class ExportResponse(BaseModel):
    """Export response schema."""
    group_id: str
    file_name: str
    row_count: int
    message: str


class GroupInfo(BaseModel):
    """Group information schema."""
    id: str
    name: str
    program_name: str
    enrollment_year: int