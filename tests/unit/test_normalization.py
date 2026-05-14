"""Unit tests for normalization utilities."""
import pytest
from app.services.excel_parser.normalization import (
    normalize_whitespace,
    normalize_line_breaks,
    normalize_discipline_name,
    normalize_grade,
    grade_to_numeric,
    is_elective_discipline,
    is_state_exam,
    is_vkr,
)


class TestNormalization:
    """Test cases for normalization functions."""

    def test_normalize_whitespace(self):
        """Test whitespace normalization."""
        assert normalize_whitespace("  hello   world  ") == "hello world"
        assert normalize_whitespace("\n\ttab\n") == "tab"

    def test_normalize_line_breaks(self):
        """Test line break normalization."""
        assert normalize_line_breaks("hello\nworld\rtest") == "hello world test"

    def test_normalize_discipline_name(self):
        """Test discipline name normalization."""
        result = normalize_discipline_name("Теория вероятностей и математическая статистика")
        assert "теория" in result
        assert "вероятностей" in result

    def test_normalize_grade(self):
        """Test grade normalization."""
        assert normalize_grade("отл") == "отл"
        assert normalize_grade("ОТЛ") == "отл"
        assert normalize_grade("отлично") == "отл"
        assert normalize_grade("хор") == "хор"
        assert normalize_grade("хорошо") == "хор"
        assert normalize_grade("уд") == "уд"
        assert normalize_grade("удовлетворительно") == "уд"
        assert normalize_grade("зчт") == "зчт"
        assert normalize_grade("зачет") == "зчт"
        assert normalize_grade("н/д") == "н/д"

    def test_grade_to_numeric(self):
        """Test grade to numeric conversion."""
        assert grade_to_numeric("отл") == 5
        assert grade_to_numeric("хор") == 4
        assert grade_to_numeric("уд") == 3
        assert grade_to_numeric("зчт") is None
        assert grade_to_numeric("unknown") is None

    def test_is_elective_discipline(self):
        """Test elective discipline detection."""
        assert is_elective_discipline("Электив 1") is True
        assert is_elective_discipline("Дисциплина по выбору") is True
        assert is_elective_discipline("Математика") is False

    def test_is_state_exam(self):
        """Test state exam detection."""
        assert is_state_exam("Государственная итоговая аттестация") is True
        assert is_state_exam("ГИА") is True
        assert is_state_exam("Государственный экзамен") is True
        assert is_state_exam("Математика") is False

    def test_is_vkr(self):
        """Test VKR detection."""
        assert is_vkr("Выпускная квалификационная работа") is True
        assert is_vkr("ВКР") is True
        assert is_vkr("Защита ВКР") is True
        assert is_vkr("Подготовка к защите ВКР") is True
        assert is_vkr("Математика") is False