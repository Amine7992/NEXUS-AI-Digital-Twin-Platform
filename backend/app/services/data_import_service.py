import csv
import io
import uuid
from datetime import UTC, datetime

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.data_import import DataImport
from app.models.metric import ObjectMetric
from app.repositories.data_import_repository import DataImportRepository
from app.repositories.environment_repository import EnvironmentRepository
from app.repositories.metric_repository import MetricRepository
from app.schemas.data_import import ImportRecord, ImportSummary, SkippedRow
from app.services.exceptions import InvalidOperation, NotFound

REQUIRED_COLUMNS = {"object_name", "key", "value"}
# The full per-row skip report can be arbitrarily large for a bad file — cap
# what's returned so one malformed CSV can't blow up the response payload.
MAX_REPORTED_SKIPS = 50


def _parse_recorded_at(raw: str | None) -> datetime:
    if not raw:
        return datetime.now(UTC)
    try:
        parsed = datetime.fromisoformat(raw.strip())
    except ValueError:
        return datetime.now(UTC)
    return parsed if parsed.tzinfo else parsed.replace(tzinfo=UTC)


async def import_csv(
    db: AsyncSession,
    environment_id: uuid.UUID,
    organization_id: uuid.UUID,
    user_id: uuid.UUID,
    filename: str,
    content: bytes,
) -> ImportSummary:
    env = await EnvironmentRepository(db).get(environment_id, organization_id)
    if env is None:
        raise NotFound("Environment not found")

    try:
        text = content.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise InvalidOperation("File must be UTF-8 encoded CSV") from exc

    reader = csv.DictReader(io.StringIO(text))
    if reader.fieldnames is None or not REQUIRED_COLUMNS.issubset(set(reader.fieldnames)):
        raise InvalidOperation(
            f"CSV must include columns: {', '.join(sorted(REQUIRED_COLUMNS))} "
            "(optional: unit, recorded_at)"
        )

    object_by_name = {o.name.strip().lower(): o for o in env.objects}
    metrics_repo = MetricRepository(db)

    imported = 0
    skipped: list[SkippedRow] = []

    for line_number, row in enumerate(reader, start=2):  # header is line 1
        name = (row.get("object_name") or "").strip()
        key = (row.get("key") or "").strip()
        raw_value = (row.get("value") or "").strip()

        obj = object_by_name.get(name.lower())
        if obj is None:
            skipped.append(SkippedRow(row=line_number, reason=f"Unknown object '{name}'"))
            continue
        if not key:
            skipped.append(SkippedRow(row=line_number, reason="Missing key"))
            continue
        try:
            value = float(raw_value)
        except ValueError:
            skipped.append(SkippedRow(row=line_number, reason=f"'{raw_value}' is not a number"))
            continue

        await metrics_repo.record(
            ObjectMetric(
                object_id=obj.id,
                key=key,
                value=value,
                unit=(row.get("unit") or "").strip() or None,
                recorded_at=_parse_recorded_at(row.get("recorded_at")),
            )
        )
        imported += 1

    record = await DataImportRepository(db).create(
        DataImport(
            environment_id=environment_id,
            created_by_id=user_id,
            filename=filename,
            rows_imported=imported,
            rows_skipped=len(skipped),
        )
    )
    await db.commit()

    return ImportSummary(
        id=record.id,
        filename=filename,
        rows_imported=imported,
        rows_skipped=len(skipped),
        skipped_rows=skipped[:MAX_REPORTED_SKIPS],
        created_at=record.created_at,
    )


async def list_imports(
    db: AsyncSession, environment_id: uuid.UUID, organization_id: uuid.UUID
) -> list[ImportRecord]:
    records = await DataImportRepository(db).list_for_environment(environment_id, organization_id)
    return [
        ImportRecord(
            id=r.id,
            filename=r.filename,
            rows_imported=r.rows_imported,
            rows_skipped=r.rows_skipped,
            created_at=r.created_at,
        )
        for r in records
    ]
