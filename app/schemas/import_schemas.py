"""Import-related Pydantic schemas."""
from datetime import datetime
from typing import Optional
from pydantic import BaseModel, Field
from app.models.enums import ImportState, FileType


class ImportUploadResponse(BaseModel):
    """Response for file upload."""
    id: str
    file_name: str
    file_type: FileType
    state: ImportState
    message: str


class ImportListItem(BaseModel):
    """Import session list item."""
    id: str
    file_name: str
    file_type: FileType
    state: ImportState
    error_count: int
    processed_count: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ImportDetail(ImportDetail):
    """Import session detail."""
    id: str
    file_name: str
    file_type: FileType
    state: ImportState
    error_count: int
    processed_count: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


class ImportErrorItem(BaseModel):
    """Import error item."""
    id: str
    row: Optional[int]
    column: Optional[int]
    message: str
    created_at: datetime

    class Config:
        from_attributes = True


class ImportErrorsResponse(BaseModel):
    """Response for import errors."""
    import_id: str
    total_errors: int
    errors: list[ImportErrorItem]


class ImportStateUpdate(BaseModel):
    """Update import state."""
    state: ImportState
    error_count: Optional[int] = None
    processed_count: Optional[int] = None


from pydantic import BaseModel as PydanticBaseModel

class ImportDetail(PydanticBaseModel):
    """Import session detail schema."""
    id: str
    file_name: str
    file_type: FileType
    state: ImportState
    error_count: int
    processed_count: int
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True