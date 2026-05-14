"""Import repository."""
from typing import Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from app.models.entities import ImportSession, ImportError, ParsedSnapshot
from app.models.enums import ImportState, FileType
from .base import BaseRepository


class ImportRepository(BaseRepository[ImportSession]):
    """Repository for import session operations."""

    def __init__(self, session: AsyncSession):
        """Initialize import repository."""
        super().__init__(ImportSession, session)

    async def get_by_state(self, state: ImportState) -> list[ImportSession]:
        """Get all imports by state."""
        result = await self.session.execute(
            select(ImportSession).where(ImportSession.state == state)
        )
        return list(result.scalars().all())

    async def get_by_file_type(self, file_type: FileType) -> list[ImportSession]:
        """Get all imports by file type."""
        result = await self.session.execute(
            select(ImportSession).where(ImportSession.file_type == file_type)
        )
        return list(result.scalars().all())

    async def update_state(
        self,
        import_id: str,
        state: ImportState,
        error_count: Optional[int] = None,
        processed_count: Optional[int] = None,
    ) -> Optional[ImportSession]:
        """Update import state."""
        import_session = await self.get(import_id)
        if import_session:
            import_session.state = state
            if error_count is not None:
                import_session.error_count = error_count
            if processed_count is not None:
                import_session.processed_count = processed_count
            await self.session.flush()
            await self.session.refresh(import_session)
        return import_session

    async def add_error(
        self,
        import_session_id: str,
        row: Optional[int],
        column: Optional[int],
        message: str,
    ) -> ImportError:
        """Add error to import session."""
        error = ImportError(
            import_session_id=import_session_id,
            row=row,
            column=column,
            message=message,
        )
        self.session.add(error)
        await self.session.flush()
        return error

    async def get_errors(self, import_session_id: str) -> list[ImportError]:
        """Get all errors for import session."""
        result = await self.session.execute(
            select(ImportError).where(
                ImportError.import_session_id == import_session_id
            )
        )
        return list(result.scalars().all())

    async def save_snapshot(
        self,
        import_session_id: str,
        raw_data: str,
    ) -> ParsedSnapshot:
        """Save parsed snapshot."""
        snapshot = ParsedSnapshot(
            import_session_id=import_session_id,
            raw_data=raw_data,
        )
        self.session.add(snapshot)
        await self.session.flush()
        return snapshot