"""String normalization utilities."""
import re
from typing import Optional, Any


def normalize_whitespace(text: str) -> str:
    """Normalize whitespace in text."""
    if not text:
        return ""
    text = re.sub(r'\s+', ' ', text)
    text = text.strip()
    return text


def normalize_line_breaks(text: str) -> str:
    """Remove line breaks and normalize text."""
    if not text:
        return ""
    text = text.replace('\n', ' ').replace('\r', ' ')
    return normalize_whitespace(text)


def normalize_discipline_name(name: str) -> str:
    """Normalize discipline name for matching."""
    if not name:
        return ""
    name = name.lower()
    name = normalize_line_breaks(name)
    name = re.sub(r'[^\w\s]', '', name)
    name = normalize_whitespace(name)
    return name


def normalize_teacher_name(name: str) -> str:
    """Normalize teacher name."""
    if not name:
        return ""
    name = normalize_whitespace(name)
    name = re.sub(r'\s+', ' ', name)
    return name


def normalize_group_name(name: str) -> str:
    """Normalize group name."""
    if not name:
        return ""
    name = normalize_whitespace(name)
    name = name.upper()
    return name


def normalize_grade(grade: str) -> Optional[str]:
    """Normalize grade value."""
    if not grade:
        return None
    grade = grade.lower().strip()
    grade_map = {
        'отл': 'отл',
        'отлично': 'отл',
        'отлично': 'отл',
        '5': 'отл',
        'хор': 'хор',
        'хорошо': 'хор',
        '4': 'хор',
        'уд': 'уд',
        'удовлетворительно': 'уд',
        '3': 'уд',
        'зчт': 'зчт',
        'зачет': 'зчт',
        'н/д': 'н/д',
        'н/д': 'н/д',
        'не определено': 'н/д',
    }
    return grade_map.get(grade, grade)


def grade_to_numeric(grade: str) -> Optional[int]:
    """Convert grade to numeric value."""
    grade = normalize_grade(grade)
    if not grade:
        return None
    numeric_map = {
        'отл': 5,
        'хор': 4,
        'уд': 3,
    }
    return numeric_map.get(grade)


def clean_cell_value(value: Any) -> str:
    """Clean cell value for display."""
    if value is None:
        return ""
    if isinstance(value, (int, float)):
        return str(int(value)) if value == int(value) else str(value)
    value = str(value).strip()
    return value if value else ""


def extract_semester_from_code(code: str) -> Optional[int]:
    """Extract semester number from discipline code."""
    if not code:
        return None
    match = re.search(r'С(\d+)', code)
    if match:
        return int(match.group(1))
    match = re.search(r'(\d+)', code)
    if match:
        return int(match.group(1))
    return None


def is_elective_discipline(name: str, code: str = "") -> bool:
    """Check if discipline is elective."""
    if not name:
        return False
    elective_indicators = ['факультатив', 'электив', 'по выбору', 'вариативная']
    name_lower = name.lower()
    return any(ind in name_lower for ind in elective_indicators)


def is_optional_discipline(name: str) -> bool:
    """Check if discipline is optional."""
    if not name:
        return False
    optional_indicators = ['optional', 'дополнительный', 'факультативный']
    name_lower = name.lower()
    return any(ind in name_lower for ind in optional_indicators)


def is_state_exam(name: str) -> bool:
    """Check if discipline is state exam."""
    if not name:
        return False
    state_exam_indicators = [
        'гия', 'государственный экзамен', 'госэкзамен',
        'государственная итоговая аттестация', 'иа',
    ]
    name_lower = name.lower()
    return any(ind in name_lower for ind in state_exam_indicators)


def is_vkr(name: str) -> bool:
    """Check if discipline is VKR (thesis)."""
    if not name:
        return False
    vkr_indicators = [
        'вкр', 'выпускная квалификационная работа',
        'защита вкр', 'подготовка к защите вкр',
        'дипломная работа', 'дп',
    ]
    name_lower = name.lower()
    return any(ind in name_lower for ind in vkr_indicators)