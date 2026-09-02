import uuid
from datetime import datetime

from pydantic import BaseModel


class SkippedRow(BaseModel):
    row: int
    reason: str


class ImportSummary(BaseModel):
    id: uuid.UUID
    filename: str
    rows_imported: int
    rows_skipped: int
    # Capped — see data_import_service.MAX_REPORTED_SKIPS. Not persisted, so
    # this list is only present on the response to the run that produced it.
    skipped_rows: list[SkippedRow]
    created_at: datetime


class ImportRecord(BaseModel):
    id: uuid.UUID
    filename: str
    rows_imported: int
    rows_skipped: int
    created_at: datetime
