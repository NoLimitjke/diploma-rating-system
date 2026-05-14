"""File validation service."""
import os
from pathlib import Path
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class ValidationError(Exception):
    """Validation error exception."""
    pass


class FileValidator:
    """Validate uploaded Excel files."""

    ALLOWED_EXTENSIONS = [".xls", ".xlsx"]
    MAX_FILE_SIZE = 10 * 1024 * 1024

    def __init__(self, max_size: Optional[int] = None):
        """Initialize file validator."""
        self.max_size = max_size or self.MAX_FILE_SIZE

    def validate(self, filename: str, file_size: int) -> tuple[bool, Optional[str]]:
        """
        Validate file by filename and size.

        Returns:
            Tuple of (is_valid: bool, error_message: Optional[str])
        """
        if file_size == 0:
            return False, "File is empty"

        if file_size > self.max_size:
            return False, f"File too large. Maximum size: {self.max_size / 1024 / 1024}MB"

        extension = Path(filename).suffix.lower()
        if extension not in self.ALLOWED_EXTENSIONS:
            return False, f"Invalid file type. Allowed: {', '.join(self.ALLOWED_EXTENSIONS)}"

        return True, None

    def validate_extension(self, filename: str) -> bool:
        """Validate file extension."""
        extension = Path(filename).suffix.lower()
        return extension in self.ALLOWED_EXTENSIONS

    def validate_size(self, size: int) -> bool:
        """Validate file size."""
        return 0 < size <= self.max_size