"""Student-related Pydantic schemas."""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel
from app.models.enums import GradeType


class StudentBase(BaseModel):
    """Base student schema."""
    full_name: str
    student_number: str
    group_id: str


class StudentCreate(StudentBase):
    """Student creation schema."""
    pass


class StudentUpdate(BaseModel):
    """Student update schema."""
    full_name: Optional[str] = None
    student_number: Optional[str] = None


class StudentGradeItem(BaseModel):
    """Student grade item."""
    discipline_name: str
    grade: GradeType
    grade_value: Optional[int]
    semester: Optional[int]

    class Config:
        from_attributes = True


class StudentDetail(BaseModel):
    """Student detail schema."""
    id: str
    full_name: str
    student_number: str
    group_id: str
    created_at: datetime

    class Config:
        from_attributes = True


class StudentWithGrades(StudentDetail):
    """Student with grades schema."""
    grades: list[StudentGradeItem] = []

    class Config:
        from_attributes = True


class StudentListResponse(BaseModel):
    """Response for student list."""
    total: int
    items: list[StudentDetail]