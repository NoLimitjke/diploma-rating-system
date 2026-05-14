"""Grades parser for student grades Excel files - keyword-based."""
import logging
import re
from typing import Optional
from .base_parser import BaseParser
from .normalization import (
    normalize_grade,
    grade_to_numeric,
    normalize_line_breaks,
)

logger = logging.getLogger(__name__)


class GradesParser(BaseParser):
    """Parser for student grades Excel files."""

    KEYWORDS = {
        'header': ['текущие оценки студентов', 'успеваемость'],
        'metadata': ['факультет', 'форма', 'семестр', 'курс', 'группа'],
        'student_name': ['фамилия и.о. студента', 'фио', 'студент'],
        'subjects': ['контрольное мероприятие', 'дисциплина', 'предмет'],
    }

    def parse(self) -> dict:
        """Parse grades file using keyword-based approach."""
        self.get_sheet(0)
        logger.info(f"Parsing grades file: {self.file_path}")

        result = {
            "faculty": None,
            "education_form": None,
            "semester": None,
            "course": None,
            "group_name": None,
            "students": [],
            "disciplines": [],
        }

        metadata = self._extract_metadata()
        result.update(metadata)
        result["group_name"] = metadata.get("group_name", "Default-Group")

        student_start, student_end, name_col = self._find_student_table()
        if student_start and student_end:
            # student_start is first student row, we need header row (student_start - 1)
            subject_cols = self._find_subject_columns(student_start - 1)
            result["disciplines"] = subject_cols
            
            students = self._extract_students(student_start, student_end, name_col, subject_cols)
            result["students"] = students
            logger.info(f"Extracted {len(students)} students and {len(subject_cols)} disciplines")

        subjects = self._find_subjects()
        for subj in subjects:
            for disc in result["disciplines"]:
                if disc.get("number") == subj.get("number"):
                    disc.update(subj)
                    break
            else:
                result["disciplines"].append(subj)

        return result

    def _search_keyword(self, keywords: list[str], start_row: int = 0, end_row: int = None) -> tuple[Optional[int], Optional[str]]:
        """Search for a keyword in rows."""
        end_row = end_row or self.sheet.nrows
        for row in range(start_row, min(end_row, 50)):
            for col in range(min(self.sheet.ncols, 15)):
                value = self.read_cell(row, col)
                if value and isinstance(value, str):
                    value_lower = value.lower()
                    for keyword in keywords:
                        if keyword in value_lower:
                            return row, value
        return None, None

    def _extract_metadata(self) -> dict:
        """Extract metadata from file."""
        metadata = {
            "faculty": None,
            "education_form": None,
            "semester": None,
            "course": None,
            "group_name": None,
        }

        for row in range(min(20, self.sheet.nrows)):
            row_text = ""
            for col in range(min(self.sheet.ncols, 15)):
                value = self.read_cell(row, col)
                if value:
                    row_text += str(value) + " "
            row_text_lower = row_text.lower()

            if "факультет" in row_text_lower:
                match = re.search(r'факультет[:\s]*([^\s|,]+)', row_text, re.IGNORECASE)
                if match:
                    metadata["faculty"] = match.group(1).strip()

            if "форма" in row_text_lower:
                if "очная" in row_text_lower:
                    metadata["education_form"] = "full_time"
                elif "заочная" in row_text_lower:
                    metadata["education_form"] = "part_time"

            if "семестр" in row_text_lower:
                match = re.search(r'семестр[:\s]*(\d+)', row_text, re.IGNORECASE)
                if match:
                    metadata["semester"] = int(match.group(1))

            if "курс" in row_text_lower:
                match = re.search(r'курс[:\s]*(\d+)', row_text, re.IGNORECASE)
                if match:
                    metadata["course"] = int(match.group(1))

            if "группа" in row_text_lower:
                match = re.search(r'группа[:\s]*([^\s|,]+)', row_text, re.IGNORECASE)
                if match:
                    metadata["group_name"] = match.group(1).strip()

        return metadata

    def _find_student_table(self) -> tuple[Optional[int], Optional[int], Optional[int]]:
        """Find student table with keywords."""
        # Try multiple keywords
        student_row = None
        for keyword in self.KEYWORDS['student_name']:
            row, _ = self._search_keyword([keyword], 0, 30)
            if row:
                student_row = row
                logger.info(f"Found student table header at row {row} with keyword: {keyword}")
                break
        
        if not student_row:
            # Fallback - look for row with "№" and "Фамилия"
            for row in range(5, 15):
                col1 = self.read_cell(row, 0)
                col2 = self.read_cell(row, 1)
                if col1 and "№" in str(col1):
                    if col2 and "фамилия" in str(col2).lower():
                        student_row = row
                        logger.info(f"Found student table at row {row} by fallback")
                        break
        
        if not student_row:
            logger.warning("Student table header not found, using row 8 as fallback")
            student_row = 8
        
        # Find name column - typically column 2 (index 1 or 2)
        name_col = 2
        for col in range(1, 5):
            header = self.read_cell(student_row, col)
            if header and isinstance(header, str):
                if "фамилия" in header.lower():
                    name_col = col
                    break
        
        start = student_row + 1
        end = start
        for row in range(start, min(start + 30, self.sheet.nrows)):
            first_cell = self.read_cell(row, 1)
            if first_cell and str(first_cell).strip():
                try:
                    int(float(first_cell))
                    end = row + 1
                except (ValueError, TypeError):
                    break
            elif not first_cell:
                break

        logger.info(f"Student table: start={start}, end={end}, name_col={name_col}")
        return start, end, name_col

    def _find_subject_columns(self, header_row: int) -> list:
        """Find subject columns from header row."""
        subjects = []
        
        # Log header row for debugging
        logger.info(f"Header row {header_row} values:")
        for col in range(min(20, self.sheet.ncols)):
            val = self.read_cell(header_row, col)
            if val:
                logger.info(f"  Col {col}: {val}")
        
        # Scan header row for subject numbers (columns with integer values)
        subject_cols = {}
        for col in range(1, self.sheet.ncols):
            value = self.read_cell(header_row, col)
            if value:
                try:
                    num = int(float(value))
                    if 1 <= num <= 20:  # Reasonable subject number range
                        subject_cols[col] = num
                except (ValueError, TypeError):
                    pass
        
        # Build subject list sorted by column position
        for col in sorted(subject_cols.keys()):
            subjects.append({
                "column": col,
                "number": subject_cols[col],
                "name": f"Предмет {subject_cols[col]}",
            })
        
        logger.info(f"Found {len(subjects)} subject columns: {[(s['column'], s['number']) for s in subjects]}")
        return subjects

    def _extract_students(self, start_row: int, end_row: int, name_col: int, disciplines: list) -> list:
        """Extract student data and grades."""
        students = []
        
        for row in range(start_row, end_row):
            student_number = self.read_cell(row, 1)
            if not student_number:
                continue
            try:
                student_num = int(float(student_number))
            except (ValueError, TypeError):
                continue

            full_name = self.read_cell(row, name_col)
            if not full_name:
                continue

            grades = {}
            for disc in disciplines:
                col = disc["column"]
                grade_value = self.read_cell(row, col)
                if grade_value:
                    grade_str = str(grade_value).strip()
                    grade_normalized = normalize_grade(grade_str)
                    if grade_normalized:
                        grades[disc["number"]] = {
                            "value": grade_normalized,
                            "numeric": grade_to_numeric(grade_normalized),
                        }

            students.append({
                "student_number": student_num,
                "full_name": normalize_line_breaks(full_name),
                "grades": grades,
            })

        return students

    def _find_subjects(self) -> list:
        """Find subjects from the second table."""
        subjects = []
        
        keyword_row, _ = self._search_keyword(self.KEYWORDS['subjects'], 20, 40)
        
        if not keyword_row:
            keyword_row = 24
        
        start = keyword_row + 1
        end = start
        for row in range(start, min(start + 30, self.sheet.nrows)):
            first_cell = self.read_cell(row, 1)
            if first_cell and str(first_cell).strip():
                try:
                    num = int(float(first_cell))
                    end = row + 1
                except (ValueError, TypeError):
                    break
            elif not first_cell:
                break

        for row in range(start, end):
            num = self.read_cell(row, 1)
            name = self.read_cell(row, 2)
            
            if num and name:
                try:
                    subj_num = int(float(num))
                    subjects.append({
                        "id": subj_num,
                        "number": subj_num,
                        "name": normalize_line_breaks(str(name)),
                    })
                except (ValueError, TypeError):
                    pass

        return subjects