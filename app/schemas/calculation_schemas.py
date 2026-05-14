"""Calculation-related Pydantic schemas."""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel
from app.models.enums import GradeType


class CalculationRunRequest(BaseModel):
    """Request to run calculation."""
    group_id: str
    import_session_id: Optional[str] = None


class CalculationRunResponse(BaseModel):
    """Response for calculation run."""
    group_id: str
    message: str
    calculation_id: Optional[str] = None


class StudentCalculationResult(BaseModel):
    """Single student calculation result."""
    student_id: str
    student_name: str
    student_number: str
    gpa: float
    qualified: bool
    reasons: list[str]
    state_exam_grade: Optional[GradeType] = None
    vkr_grade: Optional[GradeType] = None

    class Config:
        from_attributes = True


class CalculationResultsResponse(BaseModel):
    """Response for calculation results."""
    group_id: str
    total_students: int
    qualified_count: int
    results: list[StudentCalculationResult]


class ExplanationPayload(BaseModel):
    """Explanation payload for calculation."""
    student: str
    qualified: bool
    average: float
    reasons: list[str]
    state_exam_grade: Optional[GradeType] = None
    vkr_grade: Optional[GradeType] = None