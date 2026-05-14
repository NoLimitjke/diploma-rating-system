"""Table detection utilities for Excel parsing."""
import re
from typing import Optional, Tuple, List
import logging
from .normalization import normalize_line_breaks

logger = logging.getLogger(__name__)


class TableDetector:
    """Detect tables and sections in Excel sheets."""

    GRADE_HEADERS = [
        'успеваемость студентов',
        'оценки',
        'журнал',
        'студенты',
        'номер',
        'п/п',
    ]

    STUDENT_NAME_HEADER = [
        'фио',
        'студент',
        'фамилия и.о.',
        'ф.и.о.',
    ]

    DISCIPLINE_METADATA_HEADER = [
        'дисциплина',
        'преподаватель',
        'ведомость',
    ]

    CURRICULUM_HEADERS = [
        'дисциплины',
        'учебный план',
        'план',
    ]

    def find_header_row(self, sheet, search_terms: List[str], start_row: int = 0) -> Optional[int]:
        """Find row containing header with search terms."""
        for row in range(start_row, min(start_row + 20, sheet.nrows)):
            row_text = ""
            for col in range(min(10, sheet.ncols)):
                cell_value = sheet.cell_value(row, col)
                if cell_value:
                    row_text += str(cell_value).lower() + " "
            row_text = normalize_line_breaks(row_text)
            for term in search_terms:
                if term in row_text:
                    logger.info(f"Found header row {row} with term: {term}")
                    return row
        return None

    def detect_student_table(self, sheet) -> Tuple[Optional[int], Optional[int]]:
        """Detect student grades table boundaries."""
        header_row = self.find_header_row(sheet, self.GRADE_HEADERS)
        if header_row is None:
            logger.warning("Could not find student table header")
            return None, None

        student_col = None
        for col in range(sheet.ncols):
            cell_value = sheet.cell_value(header_row, col)
            if cell_value:
                cell_lower = str(cell_value).lower()
                for term in self.STUDENT_NAME_HEADER:
                    if term in cell_lower:
                        student_col = col
                        break

        if student_col is None:
            student_col = 2

        start_row = header_row + 1
        end_row = start_row
        for row in range(start_row, min(start_row + 50, sheet.nrows)):
            first_cell = sheet.cell_value(row, 1)
            if first_cell and str(first_cell).strip():
                try:
                    int(first_cell)
                    end_row = row + 1
                except ValueError:
                    break
            elif not first_cell:
                break

        logger.info(f"Detected student table: rows {start_row}-{end_row}")
        return start_row, end_row

    def detect_discipline_metadata(self, sheet, after_row: int) -> Tuple[Optional[int], Optional[int]]:
        """Detect discipline metadata table after student table."""
        for row in range(after_row, min(after_row + 20, sheet.nrows)):
            row_text = ""
            for col in range(min(15, sheet.ncols)):
                cell_value = sheet.cell_value(row, col)
                if cell_value:
                    row_text += str(cell_value).lower() + " "
            row_text = normalize_line_breaks(row_text)
            for term in self.DISCIPLINE_METADATA_HEADER:
                if term in row_text:
                    logger.info(f"Found discipline metadata at row {row}")
                    start_row = row + 1
                    end_row = start_row
                    for r in range(start_row, min(start_row + 50, sheet.nrows)):
                        first_cell = sheet.cell_value(r, 1)
                        if first_cell and str(first_cell).strip():
                            try:
                                int(first_cell)
                                end_row = r + 1
                            except ValueError:
                                break
                        elif not first_cell:
                            break
                    return start_row, end_row
        return None, None

    def detect_curriculum_table(self, sheet) -> Tuple[Optional[int], Optional[int]]:
        """Detect curriculum disciplines table."""
        header_row = self.find_header_row(sheet, self.CURRICULUM_HEADERS)
        if header_row is None:
            return None, None

        start_row = header_row + 1
        end_row = start_row
        for row in range(start_row, min(start_row + 100, sheet.nrows)):
            first_cell = sheet.cell_value(row, 0)
            if first_cell and str(first_cell).strip():
                end_row = row + 1
            elif not first_cell and end_row > start_row:
                break

        logger.info(f"Detected curriculum table: rows {start_row}-{end_row}")
        return start_row, end_row

    def find_column_by_header(self, sheet, row: int, search_terms: List[str]) -> Optional[int]:
        """Find column index by header text."""
        for col in range(sheet.ncols):
            cell_value = sheet.cell_value(row, col)
            if cell_value:
                cell_lower = str(cell_value).lower()
                for term in search_terms:
                    if term in cell_lower:
                        return col
        return None

    def extract_numeric_id(self, value: str) -> Optional[int]:
        """Extract numeric ID from string."""
        if not value:
            return None
        value = str(value).strip()
        match = re.search(r'\d+', value)
        if match:
            return int(match.group())
        return None