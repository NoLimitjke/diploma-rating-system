"""Unit tests for GPA Calculator."""
import pytest
from app.services.diploma_calculation.gpa_calculator import GPACalculator
from app.models.enums import GradeType


class TestGPACalculator:
    """Test cases for GPA Calculator."""

    @pytest.fixture
    def calculator(self):
        """Create calculator instance."""
        return GPACalculator()

    def test_calculate_with_excellent_grades(self, calculator):
        """Test GPA calculation with all excellent grades."""
        grades = [
            (GradeType.EXCELLENT, False, False),
            (GradeType.EXCELLENT, False, False),
            (GradeType.EXCELLENT, False, False),
        ]
        gpa = calculator.calculate(grades)
        assert gpa == 5.0

    def test_calculate_with_mixed_grades(self, calculator):
        """Test GPA calculation with mixed grades."""
        grades = [
            (GradeType.EXCELLENT, False, False),
            (GradeType.GOOD, False, False),
            (GradeType.GOOD, False, False),
        ]
        gpa = calculator.calculate(grades)
        assert gpa == 4.33

    def test_ignore_elective_disciplines(self, calculator):
        """Test that elective disciplines are ignored."""
        grades = [
            (GradeType.EXCELLENT, True, False),
            (GradeType.GOOD, False, False),
            (GradeType.EXCELLENT, False, False),
        ]
        gpa = calculator.calculate(grades)
        assert gpa == 4.5

    def test_ignore_optional_disciplines(self, calculator):
        """Test that optional disciplines are ignored."""
        grades = [
            (GradeType.EXCELLENT, False, True),
            (GradeType.GOOD, False, False),
            (GradeType.EXCELLENT, False, False),
        ]
        gpa = calculator.calculate(grades)
        assert gpa == 4.5

    def test_ignore_pass_grade(self, calculator):
        """Test that PASS grades are excluded from GPA."""
        grades = [
            (GradeType.PASS, False, False),
            (GradeType.GOOD, False, False),
            (GradeType.EXCELLENT, False, False),
        ]
        gpa = calculator.calculate(grades)
        assert gpa == 4.5

    def test_return_none_for_no_valid_grades(self, calculator):
        """Test return None when no valid grades."""
        grades = [
            (GradeType.PASS, False, False),
            (GradeType.NOT_DEFINED, False, False),
        ]
        gpa = calculator.calculate(grades)
        assert gpa is None