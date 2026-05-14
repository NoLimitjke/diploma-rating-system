"""Qualification engine for red diploma determination."""
from typing import Optional
import logging
from app.models.enums import GradeType
from app.core.config import settings

logger = logging.getLogger(__name__)


class QualificationEngine:
    """Engine for determining student qualification for honors diploma."""

    def __init__(self, gpa_threshold: float = None):
        """Initialize qualification engine."""
        self.gpa_threshold = gpa_threshold or settings.GPA_THRESHOLD

    def check_qualification(
        self,
        gpa: Optional[float],
        grades: list[dict],
        state_exam_grade: Optional[GradeType] = None,
        vkr_grade: Optional[GradeType] = None,
    ) -> tuple[bool, list[str]]:
        """
        Check if student qualifies for honors diploma.

        Rules:
        1. Ignore PASS disciplines
        2. Ignore elective disciplines
        3. Ignore optional disciplines
        4. GPA >= 4.75
        5. No SATISFACTORY grades
        6. State exam grade must be EXCELLENT
        7. VKR grade must be EXCELLENT

        Returns:
            Tuple of (qualified: bool, reasons: list[str])
        """
        reasons = []

        if gpa is None:
            return False, ["Не удалось рассчитать средний балл"]

        if gpa < self.gpa_threshold:
            reasons.append(f"Средний балл ниже {self.gpa_threshold}")

        has_satisfactory = False
        for grade_info in grades:
            grade = grade_info.get("grade")
            is_elective = grade_info.get("is_elective", False)
            is_optional = grade_info.get("is_optional", False)
            discipline_name = grade_info.get("discipline_name", "Неизвестно")

            if is_elective or is_optional:
                continue
            if grade == GradeType.PASS:
                continue
            if grade == GradeType.NOT_DEFINED:
                continue

            if grade == GradeType.SATISFACTORY:
                has_satisfactory = True
                reasons.append(f"Оценка \"удовлетворительно\" по дисциплине: {discipline_name}")

        # Check for satisfactory grades - disqualifies for red diploma
        if has_satisfactory:
            reasons.append("Есть оценки \"уд\" - не соответствует требованиям для красного диплома")

        qualified = len(reasons) == 0
        return qualified, reasons

    def check_gpa_requirement(self, gpa: Optional[float]) -> bool:
        """Check if GPA meets minimum requirement."""
        if gpa is None:
            return False
        return gpa >= self.gpa_threshold

    def check_no_satisfactory(
        self,
        grades: list[dict],
    ) -> tuple[bool, Optional[str]]:
        """Check if there are no SATISFACTORY grades."""
        for grade_info in grades:
            grade = grade_info.get("grade")
            is_elective = grade_info.get("is_elective", False)
            is_optional = grade_info.get("is_optional", False)

            if is_elective or is_optional:
                continue
            if grade in [GradeType.PASS, GradeType.NOT_DEFINED]:
                continue

            if grade == GradeType.SATISFACTORY:
                return False, grade_info.get("discipline_name", "Unknown")

        return True, None

    def check_state_exam(
        self,
        state_exam_grade: Optional[GradeType],
    ) -> tuple[bool, Optional[str]]:
        """Check if state exam grade is EXCELLENT."""
        if state_exam_grade is None:
            return False, "No state exam"
        if state_exam_grade != GradeType.EXCELLENT:
            return False, state_exam_grade.value
        return True, None

    def check_vkr(
        self,
        vkr_grade: Optional[GradeType],
    ) -> tuple[bool, Optional[str]]:
        """Check if VKR grade is EXCELLENT."""
        if vkr_grade is None:
            return False, "No VKR grade"
        if vkr_grade != GradeType.EXCELLENT:
            return False, vkr_grade.value
        return True, None