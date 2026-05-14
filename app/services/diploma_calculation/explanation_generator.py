"""Explanation generator for calculation results."""
from typing import Optional
import logging
from app.models.enums import GradeType

logger = logging.getLogger(__name__)


class ExplanationGenerator:
    """Generate explanation payloads for calculations."""

    def generate(
        self,
        student_name: str,
        qualified: bool,
        gpa: float,
        reasons: list[str],
        state_exam_grade: Optional[GradeType] = None,
        vkr_grade: Optional[GradeType] = None,
    ) -> dict:
        """
        Generate explanation payload.

        Example:
        {
            "student": "Иванов И.И.",
            "qualified": false,
            "average": 4.71,
            "reasons": [
                "Average score below 4.75",
                "Found satisfactory grade in Physics"
            ]
        }
        """
        explanation = {
            "student": student_name,
            "qualified": qualified,
            "average": gpa,
            "reasons": reasons,
        }

        if state_exam_grade:
            explanation["state_exam_grade"] = state_exam_grade.value

        if vkr_grade:
            explanation["vkr_grade"] = vkr_grade.value

        logger.debug(f"Generated explanation for {student_name}: qualified={qualified}")
        return explanation

    def generate_summary(
        self,
        total_students: int,
        qualified_count: int,
        results: list[dict],
    ) -> dict:
        """Generate summary of all calculations."""
        summary = {
            "total_students": total_students,
            "qualified_count": qualified_count,
            "not_qualified_count": total_students - qualified_count,
            "qualification_rate": round(qualified_count / total_students * 100, 2) if total_students > 0 else 0,
            "results": results,
        }

        return summary

    def format_reason(self, reason: str) -> str:
        """Format reason for display."""
        return reason.strip()

    def translate_reason(self, reason: str) -> str:
        """Translate technical reason to user-friendly message."""
        translations = {
            "Average score below 4.75": "Средний балл ниже 4.75",
            "Found satisfactory grade in": "Найдена оценка удовлетворительно в дисциплине",
            "State exam grade is not EXCELLENT": "Оценка за государственный экзамен не \"отлично\"",
            "VKR grade is not EXCELLENT": "Оценка за ВКР не \"отлично\"",
            "No state exam grade found": "Не найдена оценка за государственный экзамен",
            "No VKR grade found": "Не найдена оценка за ВКР",
            "No valid GPA calculated": "Невозможно рассчитать средний балл",
        }
        return translations.get(reason, reason)