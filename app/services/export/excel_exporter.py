"""Excel export service for red diploma reports."""
import io
from datetime import datetime
from typing import Optional
import logging
from openpyxl import Workbook
from openpyxl.styles import Font, Alignment, PatternFill, Border, Side
from openpyxl.utils import get_column_letter

logger = logging.getLogger(__name__)


class ExcelExporter:
    """Export calculation results to Excel."""

    HEADER_FILL = PatternFill(start_color="4472C4", end_color="4472C4", fill_type="solid")
    HEADER_FONT = Font(bold=True, color="FFFFFF", size=11)
    QUALIFIED_FILL = PatternFill(start_color="C6EFCE", end_color="C6EFCE", fill_type="solid")
    NOT_QUALIFIED_FILL = PatternFill(start_color="FFC7CE", end_color="FFC7CE", fill_type="solid")
    BORDER = Border(
        left=Side(style="thin"),
        right=Side(style="thin"),
        top=Side(style="thin"),
        bottom=Side(style="thin"),
    )

    def __init__(self):
        """Initialize Excel exporter."""
        self.workbook = None

    def export(
        self,
        group_name: str,
        results: list[dict],
    ) -> bytes:
        """
        Export results to Excel file.

        Export columns:
        - Student name
        - GPA
        - Qualification status
        - Rejection reasons
        - State exam grade
        - VKR grade
        """
        wb = Workbook()
        ws = wb.active
        ws.title = "Red Diploma Report"

        headers = [
            "ФИО студента",
            "Средний балл",
            "Статус",
            "Причины отказа",
            "Оценка за госэкзамен",
            "Оценка за ВКР",
        ]
        self._write_headers(ws, headers)

        for idx, result in enumerate(results, start=2):
            self._write_row(ws, idx, result)

        self._adjust_column_width(ws)

        buffer = io.BytesIO()
        wb.save(buffer)
        buffer.seek(0)

        logger.info(f"Exported {len(results)} results for group {group_name}")
        return buffer.getvalue()

    def _write_headers(self, ws, headers: list):
        """Write header row."""
        for col_idx, header in enumerate(headers, start=1):
            cell = ws.cell(row=1, column=col_idx, value=header)
            cell.font = self.HEADER_FONT
            cell.fill = self.HEADER_FILL
            cell.alignment = Alignment(horizontal="center", vertical="center")
            cell.border = self.BORDER

    def _write_row(self, ws, row: int, result: dict):
        """Write data row."""
        cells = [
            result.get("student_name", ""),
            result.get("gpa", ""),
            "Да" if result.get("qualified") else "Нет",
            "; ".join(result.get("reasons", [])) if result.get("reasons") else "",
            result.get("state_exam_grade", ""),
            result.get("vkr_grade", ""),
        ]

        for col_idx, value in enumerate(cells, start=1):
            cell = ws.cell(row=row, column=col_idx, value=value)
            cell.border = self.BORDER
            cell.alignment = Alignment(horizontal="left", vertical="center")

            if col_idx == 3:
                if result.get("qualified"):
                    cell.fill = self.QUALIFIED_FILL
                else:
                    cell.fill = self.NOT_QUALIFIED_FILL

    def _adjust_column_width(self, ws):
        """Adjust column widths."""
        column_widths = [30, 15, 10, 40, 20, 20]
        for idx, width in enumerate(column_widths, start=1):
            ws.column_dimensions[get_column_letter(idx)].width = width

    def export_to_file(
        self,
        group_name: str,
        results: list[dict],
        output_path: str,
    ) -> str:
        """Export to file and return path."""
        excel_data = self.export(group_name, results)
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"red_diploma_{group_name}_{timestamp}.xlsx"
        filepath = f"{output_path}/{filename}"

        with open(filepath, "wb") as f:
            f.write(excel_data)

        logger.info(f"Saved export to {filepath}")
        return filepath