"""Base parser for Excel files."""
import xlrd
from abc import ABC, abstractmethod
from typing import Optional, Any
from pathlib import Path
import logging

logger = logging.getLogger(__name__)


class BaseParser(ABC):
    """Abstract base class for Excel parsers."""

    def __init__(self, file_path: str):
        """Initialize parser with file path."""
        self.file_path = file_path
        self.workbook: Optional[xlrd.book.Book] = None
        self.sheet: Optional[xlrd.sheet.Sheet] = None

    def open_workbook(self) -> None:
        """Open Excel workbook."""
        try:
            self.workbook = xlrd.open_workbook(
                self.file_path,
                encoding_override="utf-8",
            )
            logger.info(f"Opened workbook: {self.file_path}")
        except Exception as e:
            logger.error(f"Failed to open workbook: {e}")
            raise

    def get_sheet(self, sheet_index: int = 0) -> xlrd.sheet.Sheet:
        """Get sheet by index."""
        if not self.workbook:
            self.open_workbook()
        self.sheet = self.workbook.sheet_by_index(sheet_index)
        return self.sheet

    def get_sheet_by_name(self, name: str) -> xlrd.sheet.Sheet:
        """Get sheet by name."""
        if not self.workbook:
            self.open_workbook()
        self.sheet = self.workbook.sheet_by_name(name)
        return self.sheet

    def read_cell(self, row: int, col: int) -> Any:
        """Read cell value with safe handling."""
        if self.sheet is None:
            raise ValueError("Sheet not initialized")
        try:
            if row >= self.sheet.nrows or col >= self.sheet.ncols:
                return None
            value = self.sheet.cell_value(row, col)
            if isinstance(value, str):
                return value.strip()
            return value
        except Exception:
            return None

    def read_row(self, row: int, max_col: Optional[int] = None) -> list:
        """Read entire row."""
        if self.sheet is None:
            raise ValueError("Sheet not initialized")
        max_col = max_col or self.sheet.ncols
        return [self.read_cell(row, col) for col in range(min(max_col, self.sheet.ncols))]

    def get_merged_cells(self) -> list:
        """Get list of merged cell ranges."""
        if self.sheet is None:
            return []
        return self.sheet.merged_cells

    def is_merged_cell(self, row: int, col: int) -> bool:
        """Check if cell is part of merged range."""
        if self.sheet is None:
            return False
        for crange in self.sheet.merged_cells:
            rlo, rhi, clo, chi = crange
            if rlo <= row < rhi and clo <= col < chi:
                return True
        return False

    def get_merged_cell_value(self, row: int, col: int) -> Any:
        """Get value of merged cell (returns value from top-left cell)."""
        if self.sheet is None:
            return None
        for crange in self.sheet.merged_cells:
            rlo, rhi, clo, chi = crange
            if rlo <= row < rhi and clo <= col < chi:
                return self.read_cell(rlo, clo)
        return self.read_cell(row, col)

    @abstractmethod
    def parse(self) -> dict:
        """Parse the Excel file and return structured data."""
        pass

    def close(self) -> None:
        """Close workbook."""
        self.workbook = None
        self.sheet = None