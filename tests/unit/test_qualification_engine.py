"""Unit tests for Qualification Engine."""
import pytest
from app.services.diploma_calculation.qualification_engine import QualificationEngine
from app.models.enums import GradeType


class TestQualificationEngine:
    """Test cases for Qualification Engine."""

    @pytest.fixture
    def engine(self):
        """Create engine instance."""
        return QualificationEngine(gpa_threshold=4.75)

    def test_qualified_with_all_requirements(self, engine):
        """Test qualified when all requirements met."""
        grades = [
            {"grade": GradeType.EXCELLENT, "discipline_name": "Math", "is_elective": False, "is_optional": False},
            {"grade": GradeType.EXCELLENT, "discipline_name": "Physics", "is_elective": False, "is_optional": False},
        ]
        qualified, reasons = engine.check_qualification(5.0, grades, GradeType.EXCELLENT, GradeType.EXCELLENT)
        assert qualified is True
        assert len(reasons) == 0

    def test_not_qualified_below_gpa_threshold(self, engine):
        """Test not qualified when GPA below threshold."""
        grades = [
            {"grade": GradeType.GOOD, "discipline_name": "Math", "is_elective": False, "is_optional": False},
        ]
        qualified, reasons = engine.check_qualification(4.5, grades, GradeType.EXCELLENT, GradeType.EXCELLENT)
        assert qualified is False
        assert any("4.75" in r for r in reasons)

    def test_not_qualified_with_satisfactory_grade(self, engine):
        """Test not qualified when SATISFACTORY grade exists."""
        grades = [
            {"grade": GradeType.EXCELLENT, "discipline_name": "Math", "is_elective": False, "is_optional": False},
            {"grade": GradeType.SATISFACTORY, "discipline_name": "Physics", "is_elective": False, "is_optional": False},
        ]
        qualified, reasons = engine.check_qualification(4.75, grades, GradeType.EXCELLENT, GradeType.EXCELLENT)
        assert qualified is False
        assert any("satisfactory" in r.lower() for r in reasons)

    def test_not_qualified_without_state_exam(self, engine):
        """Test not qualified when no state exam."""
        grades = [
            {"grade": GradeType.EXCELLENT, "discipline_name": "Math", "is_elective": False, "is_optional": False},
        ]
        qualified, reasons = engine.check_qualification(5.0, grades, None, GradeType.EXCELLENT)
        assert qualified is False
        assert any("state exam" in r.lower() for r in reasons)

    def test_not_qualified_state_exam_not_excellent(self, engine):
        """Test not qualified when state exam not EXCELLENT."""
        grades = [
            {"grade": GradeType.EXCELLENT, "discipline_name": "Math", "is_elective": False, "is_optional": False},
        ]
        qualified, reasons = engine.check_qualification(5.0, grades, GradeType.GOOD, GradeType.EXCELLENT)
        assert qualified is False
        assert any("state exam" in r.lower() for r in reasons)

    def test_not_qualified_without_vkr(self, engine):
        """Test not qualified when no VKR grade."""
        grades = [
            {"grade": GradeType.EXCELLENT, "discipline_name": "Math", "is_elective": False, "is_optional": False},
        ]
        qualified, reasons = engine.check_qualification(5.0, grades, GradeType.EXCELLENT, None)
        assert qualified is False
        assert any("vkr" in r.lower() for r in reasons)