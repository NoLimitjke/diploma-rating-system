"""Utility helper functions."""
import uuid
import re
from datetime import datetime
from typing import Optional


def generate_uuid() -> str:
    """Generate UUID string."""
    return str(uuid.uuid4())


def parse_date(date_str: str) -> Optional[datetime]:
    """Parse date string to datetime."""
    formats = [
        "%d.%m.%Y",
        "%d.%m.%Y %H:%M:%S",
        "%Y-%m-%d",
        "%Y-%m-%d %H:%M:%S",
    ]
    for fmt in formats:
        try:
            return datetime.strptime(date_str, fmt)
        except ValueError:
            continue
    return None


def sanitize_filename(filename: str) -> str:
    """Sanitize filename by removing special characters."""
    filename = re.sub(r'[^\w\s\-.]', '', filename)
    filename = re.sub(r'\s+', '_', filename)
    return filename


def truncate_string(text: str, max_length: int = 100) -> str:
    """Truncate string to max length."""
    if len(text) <= max_length:
        return text
    return text[:max_length - 3] + "..."


def format_gpa(gpa: float) -> str:
    """Format GPA for display."""
    return f"{gpa:.2f}"


def parse_russian_grade(grade_str: str) -> Optional[str]:
    """Parse Russian grade to standard format."""
    grade_map = {
        'отл': 'excellent',
        'отлично': 'excellent',
        '5': 'excellent',
        'хор': 'good',
        'хорошо': 'good',
        '4': 'good',
        'уд': 'satisfactory',
        'удовлетворительно': 'satisfactory',
        '3': 'satisfactory',
        'зчт': 'pass',
        'зачет': 'pass',
    }
    return grade_map.get(grade_str.lower().strip())