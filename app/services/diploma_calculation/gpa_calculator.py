"""GPA calculation service."""
from typing import Optional
import logging
from app.models.enums import GradeType

logger = logging.getLogger(__name__)


class GPACalculator:
    """Calculate Grade Point Average for students."""

    GRADE_VALUES = {
        GradeType.EXCELLENT: 5,
        GradeType.GOOD: 4,
        GradeType.SATISFACTORY: 3,
        GradeType.PASS: None,  # Зачёты не учитываются
    }

    EXCLUDED_GRADES = [
        GradeType.PASS,
        GradeType.NOT_DEFINED,
    ]

    def calculate(
        self,
        grades: list[tuple[GradeType, bool, bool]],
    ) -> Optional[float]:
        """
        Calculate GPA from grades.

        Args:
            grades: List of tuples (grade, is_elective, is_optional)

        Returns:
            GPA as float or None if no valid grades
        """
        total_points = 0
        count = 0
        excluded_reasons = []

        for grade, is_elective, is_optional in grades:
            # Пропускаем элективные дисциплины
            if is_elective:
                excluded_reasons.append("elective")
                logger.debug(f"Skipping elective: {grade}")
                continue
            
            # Пропускаем факультативные (optional) дисциплины
            if is_optional:
                excluded_reasons.append("optional")
                logger.debug(f"Skipping optional: {grade}")
                continue

            # Пропускаем зачёты и неопределённые оценки
            if grade in self.EXCLUDED_GRADES:
                excluded_reasons.append(str(grade.value))
                logger.debug(f"Skipping excluded grade: {grade}")
                continue

            grade_value = self.GRADE_VALUES.get(grade)
            if grade_value is None:
                logger.warning(f"Unknown grade type: {grade}")
                continue

            total_points += grade_value
            count += 1
            logger.debug(f"Added grade: {grade} = {grade_value}")

        if count == 0:
            logger.warning(f"No valid grades for GPA calculation. Excluded: {excluded_reasons}")
            return None

        gpa = total_points / count
        logger.info(f"Calculated GPA: {gpa:.2f} from {count} grades")
        return round(gpa, 2)

    def calculate_with_details(
        self,
        grades: list[dict],
    ) -> dict:
        """
        Calculate GPA with detailed breakdown.

        Args:
            grades: List of dicts with grade, discipline info

        Returns:
            Dict with GPA and details
        """
        valid_grades = []
        excluded_elective = []
        excluded_optional = []
        excluded_pass = []
        excluded_undefined = []

        for grade_info in grades:
            grade = grade_info.get("grade")
            is_elective = grade_info.get("is_elective", False)
            is_optional = grade_info.get("is_optional", False)
            discipline_name = grade_info.get("discipline_name", "Unknown")

            # Пропускаем элективные дисциплины
            if is_elective:
                excluded_elective.append(discipline_name)
                continue
            
            # Пропускаем факультативные дисциплины
            if is_optional:
                excluded_optional.append(discipline_name)
                continue
            
            # Пропускаем зачёты (PASS)
            if grade == GradeType.PASS:
                excluded_pass.append(discipline_name)
                continue
            
            # Пропускаем неопределённые оценки
            if grade == GradeType.NOT_DEFINED:
                excluded_undefined.append(discipline_name)
                continue

            valid_grades.append((grade, is_elective, is_optional))

        gpa = self.calculate(valid_grades)

        return {
            "gpa": gpa,
            "valid_grades_count": len(valid_grades),
            "excluded_elective": excluded_elective,
            "excluded_optional": excluded_optional,
            "excluded_pass": excluded_pass,
            "excluded_undefined": excluded_undefined,
        }