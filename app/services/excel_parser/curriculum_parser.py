"""Curriculum parser for education plan Excel files - keyword-based."""
import logging
import re
from typing import Optional
from .base_parser import BaseParser
from .normalization import normalize_line_breaks, normalize_discipline_name

logger = logging.getLogger(__name__)


class CurriculumParser(BaseParser):
    """Parser for curriculum/education plan Excel files."""

    def parse(self) -> dict:
        """Parse curriculum file using keyword-based approach."""
        logger.info(f"Parsing curriculum file: {self.file_path}")

        result = {
            "faculty": None,
            "specialization": None,
            "degree_type": None,
            "education_form": None,
            "program_direction": None,
            "disciplines": [],
        }

        if not self.workbook:
            self.open_workbook()
            
        if not self.workbook:
            logger.warning("Could not open workbook")
            return result

        sheet_found = False
        for sheet_name in self.workbook.sheet_names():
            if "дисциплин" in sheet_name.lower():
                self.get_sheet_by_name(sheet_name)
                sheet_found = True
                logger.info(f"Found disciplines sheet: {sheet_name}")
                break

        if not sheet_found:
            self.get_sheet(0)

        if self.sheet is None:
            logger.warning("No sheet found in workbook")
            return result

        metadata = self._extract_metadata()
        result.update(metadata)

        disciplines = self._extract_disciplines()
        result["disciplines"] = disciplines
        logger.info(f"Extracted {len(disciplines)} disciplines from curriculum")

        return result

    def _extract_metadata(self) -> dict:
        """Extract metadata from file."""
        metadata = {
            "faculty": None,
            "specialization": None,
            "degree_type": None,
            "education_form": None,
            "program_direction": None,
        }

        for row in range(min(10, self.sheet.nrows)):
            row_text = ""
            for col in range(min(self.sheet.ncols, 20)):
                value = self.read_cell(row, col)
                if value:
                    row_text += str(value) + " "
            row_text_lower = row_text.lower()

            if "направление подготовки" in row_text_lower:
                match = re.search(r'(\d{2}\.\d{2}\.\d+)', row_text)
                if match:
                    metadata["program_direction"] = match.group(1)

            if "факультет" in row_text_lower:
                match = re.search(r'факультет[:\s]*([^\s|,;]+)', row_text, re.IGNORECASE)
                if match:
                    metadata["faculty"] = match.group(1).strip()

            if "квалификация" in row_text_lower:
                if "бакалавр" in row_text_lower:
                    metadata["degree_type"] = "bachelor"
                elif "магистр" in row_text_lower:
                    metadata["degree_type"] = "master"

            if "форма" in row_text_lower and "обучени" in row_text_lower:
                if "очн" in row_text_lower:
                    metadata["education_form"] = "full_time"
                elif "заочн" in row_text_lower:
                    metadata["education_form"] = "part_time"

        return metadata

    def _extract_disciplines(self) -> list:
        """Extract disciplines from sheet."""
        disciplines = []
        
        header_row = None
        for row in range(min(20, self.sheet.nrows)):
            value = self.read_cell(row, 0)
            if value and isinstance(value, str):
                if "дисциплин" in value.lower() or "индекс" in value.lower() or "наименовани" in value.lower():
                    header_row = row
                    break

        if not header_row:
            header_row = 11

        start_row = header_row + 1
        for row in range(start_row, min(start_row + 100, self.sheet.nrows)):
            block = self.read_cell(row, 0)
            if block and isinstance(block, str):
                if "блок" in block.lower():
                    continue
            
            code = self.read_cell(row, 1)
            name = self.read_cell(row, 2)
            
            if not code or not name:
                continue
            
            code_str = str(code).strip()
            name_str = str(name).strip()
            
            if not name_str or len(name_str) < 2:
                continue
            
            semester = None
            for col in range(3, min(10, self.sheet.ncols)):
                val = self.read_cell(row, col)
                if val:
                    try:
                        semester = int(float(val))
                        break
                    except (ValueError, TypeError):
                        pass

            is_elective = "электив" in name_str.lower() or "по выбору" in name_str.lower()
            is_optional = "факультатив" in name_str.lower()
            is_state_exam = "гия" in name_str.lower() or "государствен" in name_str.lower()
            is_vkr = "вкр" in name_str.lower() or "выпускн" in name_str.lower() or "защита" in name_str.lower()

            disciplines.append({
                "code": code_str,
                "name": name_str,
                "normalized_name": normalize_discipline_name(name_str),
                "semester": semester,
                "is_elective": is_elective,
                "is_optional": is_optional,
                "is_state_exam": is_state_exam,
                "is_vkr": is_vkr,
            })

        return disciplines