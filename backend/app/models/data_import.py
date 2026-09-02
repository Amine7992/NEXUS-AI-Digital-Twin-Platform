import uuid

from sqlalchemy import ForeignKey, Integer, String
from sqlalchemy.orm import Mapped, mapped_column

from app.core.database import Base
from app.models.base import TimestampMixin, UUIDPrimaryKeyMixin


class DataImport(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    """Audit record for one CSV import run (docs/database.md's DataSource).

    Deliberately doesn't persist a row-level `Dataset` alongside this: the
    imported values already live in `ObjectMetric`, so a second copy would
    just be duplicated storage. This keeps the count of what happened
    (imported/skipped) without re-storing the data itself.
    """

    __tablename__ = "data_imports"

    environment_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("environments.id", ondelete="CASCADE"), index=True
    )
    created_by_id: Mapped[uuid.UUID] = mapped_column(
        ForeignKey("users.id", ondelete="CASCADE"), index=True
    )
    filename: Mapped[str] = mapped_column(String(255))
    rows_imported: Mapped[int] = mapped_column(Integer)
    rows_skipped: Mapped[int] = mapped_column(Integer)
