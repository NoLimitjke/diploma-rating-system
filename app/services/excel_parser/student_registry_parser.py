"""Student registry parser for student list Excel files."""
import logging
import re
from typing import Optional
from .base_parser import BaseParser
from .normalization import normalize_line_breaks

logger = logging.getLogger(__name__)


class StudentRegistryParser(BaseParser):
    """Parser for student list/registry Excel files."""

    def parse(self) -> dict:
        """Parse student registry file and return structured data."""
        logger.info(f"Parsing student registry file: {self.file_path}")

        result = {
            "group_name": None,
            "specialization": None,
            "enrollment_year": None,
            "students": [],
            "diploma_distinction": [],
        }

        metadata = self._extract_metadata()
        result.update(metadata)

        students = self._extract_students()
        result["students"] = students
        logger.info(f"Extracted {len(students)} students from registry")

        return result

    def _extract_metadata(self) -> dict:
        """Extract metadata from file."""
        metadata = {
            "group_name": None,
            "specialization": None,
            "enrollment_year": None,
        }

        for row in range(min(20, self.sheet.nrows)):
            row_text = ""
            for col in range(min(self.sheet.ncols, 10)):
                value = self.read_cell(row, col)
                if value:
                    row_text += str(value) + " "
            row_text_lower = row_text.lower()

            if "группа" in row_text_lower:
                match = re.search(r'группа[:\s]*([^\s,;]+)', row_text_lower)
                if match:
                    metadata["group_name"] = match.group(1).strip()

            if "направление" in row_text_lower or "специальность" in row_text_lower:
                match = re.search(r'\d{2}\.\d{2}\.\d+', row_text)
                if match:
                    metadata["specialization"] = match.group()

            if "год" in row_text_lower and "поступлен" in row_text_lower:
                match = re.search(r'(20\d{2})', row_text)
                if match:
                    metadata["enrollment_year"] = int(match.group(1))

        return metadata

    def _extract_students(self) -> list:
        """Extract student data from registry."""
        students = []
        in_table = False

        for row in range(self.sheet.nrows):
            first_cell = self.read_cell(row, 0)
            second_cell = self.read_cell(row, 1)

            if first_cell and str(first_cell).strip():
                if str(first_cell).replace('.', '').isdigit():
                    in_table = True
            elif in_table:
                break

            if not in_table:
                continue

            student_number = None
            if first_cell:
                try:
                    student_number = int(float(first_cell))
                except (ValueError, TypeError):
                    pass

            if not student_number:
                continue

            full_name = None
            for col in range(1, self.sheet.ncols):
                value = self.read_cell(row, col)
                if value and isinstance(value, str):
                    value_clean = value.strip()
                    if value_clean and not value_clean.isdigit():
                        if len(value_clean) > 5:
                            full_name = value_clean
                            break

            if full_name:
                students.append({
                    "student_number": student_number,
                    "full_name": normalize_line_breaks(full_name),
                })

        return students