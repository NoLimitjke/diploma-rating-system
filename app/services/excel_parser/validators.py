"""Validation utilities for parsed data."""
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class FileValidator:
    """Validate Excel files before parsing."""

    ALLOWED_EXTENSIONS = [".xls", ".xlsx"]
    MAX_FILE_SIZE = 10 * 1024 * 1024

    def validate_file_extension(self, filename: str) -> bool:
        """Validate file extension."""
        ext = filename.lower().split('.')[-1]
        return f".{ext}" in self.ALLOWED_EXTENSIONS

    def validate_file_size(self, size: int) -> bool:
        """Validate file size."""
        return size <= self.MAX_FILE_SIZE


class DataValidator:
    """Validate parsed data integrity."""

    def validate_student_data(self, student: dict) -> tuple[bool, Optional[str]]:
        """Validate student data."""
        if not student.get("full_name"):
            return False, "Missing student name"
        if not student.get("student_number"):
            return False, "Missing student number"
        return True, None

    def validate_grade(self, grade: str) -> tuple[bool, Optional[str]]:
        """Validate grade value."""
        valid_grades = ["отл", "хор", "уд", "зчт", "н/д", "н/д"]
        grade_normalized = grade.lower().strip() if grade else ""
        if grade_normalized and grade_normalized not in valid_grades:
            return False, f"Invalid grade: {grade}"
        return True, None

    def validate_discipline_data(self, discipline: dict) -> tuple[bool, Optional[str]]:
        """Validate discipline data."""
        if not discipline.get("name"):
            return False, "Missing discipline name"
        return True, None

    def validate_curriculum_data(self, curriculum: dict) -> tuple[bool, Optional[str]]:
        """Validate curriculum data."""
        if not curriculum.get("name"):
            return False, "Missing curriculum name"
        if not curriculum.get("code"):
            return False, "Missing curriculum code"
        return True, None