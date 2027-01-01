"""SQLite-backed persistence for managed jobs."""

import json
import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Any
from uuid import UUID

from engine.contracts.job import (
    Job,
    JobCategory,
    JobCreationType,
    JobMode,
    JobStatus,
)
from engine.contracts.job_management import (
    JobConfigurationSnapshot,
    ManagedJob,
)
from engine.contracts.job_repository import (
    CorruptJobRecordError,
    DuplicatePersistedJobError,
    InvalidManagedJobForPersistenceError,
    JobPersistenceError,
    PersistedJobNotFoundError,
)


class SQLiteJobRepository:
    """Persist ManagedJob records in a SQLite database."""

    _SCHEMA = """
        CREATE TABLE IF NOT EXISTS jobs (
            id TEXT PRIMARY KEY,
            job_data TEXT NOT NULL,
            config_schema_version TEXT NOT NULL,
            config_payload TEXT NOT NULL
        )
    """

    def __init__(self, database_path: str | Path) -> None:
        if not isinstance(database_path, (str, Path)):
            raise ValueError("database_path must be a string or Path")

        if isinstance(database_path, str) and not database_path.strip():
            raise ValueError("database_path must not be empty")

        self._database_path = str(database_path)
        self._closed = False

        try:
            self._connection = sqlite3.connect(
                self._database_path,
                timeout=5.0,
            )
            self._connection.row_factory = sqlite3.Row
            self._initialize_schema()
        except sqlite3.Error as exc:
            raise JobPersistenceError(
                f"Could not initialize job database: {exc}"
            ) from exc

    def _ensure_open(self) -> None:
        if self._closed:
            raise JobPersistenceError("Job repository is closed")

    def _initialize_schema(self) -> None:
        """Create the jobs table if it does not already exist."""
        with self._connection:
            self._connection.execute(self._SCHEMA)

    @staticmethod
    def _validate_managed_job(managed_job: ManagedJob) -> None:
        """Validate the job and its configuration before persistence."""
        if not isinstance(managed_job, ManagedJob):
            raise InvalidManagedJobForPersistenceError(
                "managed_job must be a ManagedJob"
            )

        try:
            managed_job.job.validate()

            # Reconstructing the snapshot validates its current fields.
            JobConfigurationSnapshot(
                schema_version=managed_job.configuration.schema_version,
                payload=managed_job.configuration.payload,
            )
        except (AttributeError, TypeError, ValueError) as exc:
            raise InvalidManagedJobForPersistenceError(
                f"managed_job is invalid: {exc}"
            ) from exc

    @staticmethod
    def _serialize_job(job: Job) -> str:
        """Serialize the execution record as deterministic JSON."""
        data = job.to_dict()

        # Progress is derived from processed_items and total_items.
        # It is deliberately not stored as an independent value.
        data.pop("progress", None)

        try:
            return json.dumps(
                data,
                sort_keys=True,
                separators=(",", ":"),
                allow_nan=False,
            )
        except (TypeError, ValueError) as exc:
            raise InvalidManagedJobForPersistenceError(
                f"Job cannot be serialized: {exc}"
            ) from exc

    @staticmethod
    def _deserialize_managed_job(
        job_data: str,
        config_schema_version: str,
        config_payload: str,
    ) -> ManagedJob:
        """Reconstruct and validate a ManagedJob from database values."""
        try:
            data: Any = json.loads(job_data)

            if not isinstance(data, dict):
                raise ValueError("job_data must contain a JSON object")

            legacy_fields = {
                "id",
                "category",
                "mode",
                "status",
                "total_items",
                "processed_items",
                "cancellation_requested",
                "created_at",
                "updated_at",
                "parent_job_id",
                "source_job_id",
                "attempt_number",
                "creation_type",
            }
            current_fields = legacy_fields | {"failure_reason"}

            if set(data) not in (legacy_fields, current_fields):
                raise ValueError(
                    "job_data contains missing or unexpected fields"
                )

            job = Job(
                id=UUID(data["id"]),
                category=JobCategory(data["category"]),
                mode=JobMode(data["mode"]),
                status=JobStatus(data["status"]),
                total_items=data["total_items"],
                processed_items=data["processed_items"],
                cancellation_requested=data["cancellation_requested"],
                created_at=datetime.fromisoformat(data["created_at"]),
                updated_at=datetime.fromisoformat(data["updated_at"]),
                parent_job_id=(
                    UUID(data["parent_job_id"])
                    if data["parent_job_id"] is not None
                    else None
                ),
                source_job_id=(
                    UUID(data["source_job_id"])
                    if data["source_job_id"] is not None
                    else None
                ),
                attempt_number=data["attempt_number"],
                creation_type=JobCreationType(data["creation_type"]),
                failure_reason=data.get("failure_reason"),
            )

            configuration = JobConfigurationSnapshot(
                schema_version=config_schema_version,
                payload=config_payload,
            )

            return ManagedJob(
                job=job,
                configuration=configuration,
            )

        except (
            AttributeError,
            KeyError,
            TypeError,
            ValueError,
            json.JSONDecodeError,
        ) as exc:
            raise CorruptJobRecordError(
                f"Stored job record is invalid: {exc}"
            ) from exc

    @staticmethod
    def _validate_job_id(job_id: UUID) -> None:
        if not isinstance(job_id, UUID):
            raise PersistedJobNotFoundError(
                "job_id must be a UUID"
            )

    def create(self, managed_job: ManagedJob) -> None:
        """Insert a new record; never replace an existing job."""
        self._ensure_open()
        self._validate_managed_job(managed_job)

        job_id = managed_job.job.id
        job_data = self._serialize_job(managed_job.job)

        try:
            with self._connection:
                self._connection.execute(
                    """
                    INSERT INTO jobs (
                        id,
                        job_data,
                        config_schema_version,
                        config_payload
                    )
                    VALUES (?, ?, ?, ?)
                    """,
                    (
                        str(job_id),
                        job_data,
                        managed_job.configuration.schema_version,
                        managed_job.configuration.payload,
                    ),
                )
        except sqlite3.IntegrityError as exc:
            raise DuplicatePersistedJobError(
                f"Job ID already exists: {job_id}"
            ) from exc
        except sqlite3.Error as exc:
            raise JobPersistenceError(
                f"Could not create job record: {exc}"
            ) from exc

    def get(self, job_id: UUID) -> ManagedJob:
        """Retrieve one record by UUID."""
        self._ensure_open()
        self._validate_job_id(job_id)

        try:
            row = self._connection.execute(
                """
                SELECT
                    job_data,
                    config_schema_version,
                    config_payload
                FROM jobs
                WHERE id = ?
                """,
                (str(job_id),),
            ).fetchone()
        except sqlite3.Error as exc:
            raise JobPersistenceError(
                f"Could not retrieve job record: {exc}"
            ) from exc

        if row is None:
            raise PersistedJobNotFoundError(
                f"Job ID does not exist: {job_id}"
            )

        managed_job = self._deserialize_managed_job(
            row["job_data"],
            row["config_schema_version"],
            row["config_payload"],
        )

        if managed_job.job.id != job_id:
            raise CorruptJobRecordError(
                "Stored job ID does not match its database key"
            )

        return managed_job

    def update(self, managed_job: ManagedJob) -> None:
        """Update an existing record without inserting a new one."""
        self._ensure_open()
        self._validate_managed_job(managed_job)

        job_id = managed_job.job.id
        job_data = self._serialize_job(managed_job.job)

        try:
            with self._connection:
                cursor = self._connection.execute(
                    """
                    UPDATE jobs
                    SET
                        job_data = ?,
                        config_schema_version = ?,
                        config_payload = ?
                    WHERE id = ?
                    """,
                    (
                        job_data,
                        managed_job.configuration.schema_version,
                        managed_job.configuration.payload,
                        str(job_id),
                    ),
                )

                if cursor.rowcount == 0:
                    raise PersistedJobNotFoundError(
                        f"Job ID does not exist: {job_id}"
                    )

        except PersistedJobNotFoundError:
            raise
        except sqlite3.Error as exc:
            raise JobPersistenceError(
                f"Could not update job record: {exc}"
            ) from exc

    def list_all(self) -> tuple[ManagedJob, ...]:
        """Return every persisted job ordered by creation time and ID."""
        self._ensure_open()

        try:
            rows = self._connection.execute(
                """
                SELECT
                    id,
                    job_data,
                    config_schema_version,
                    config_payload
                FROM jobs
                ORDER BY
                    json_extract(job_data, '$.created_at'),
                    id
                """
            ).fetchall()
        except sqlite3.Error as exc:
            raise JobPersistenceError(
                f"Could not list job records: {exc}"
            ) from exc

        managed_jobs = []

        for row in rows:
            managed_job = self._deserialize_managed_job(
                row["job_data"],
                row["config_schema_version"],
                row["config_payload"],
            )

            if str(managed_job.job.id) != row["id"]:
                raise CorruptJobRecordError(
                    "Stored job ID does not match its database key"
                )

            managed_jobs.append(managed_job)

        return tuple(managed_jobs)

    def close(self) -> None:
        """Close the underlying SQLite connection."""
        if self._closed:
            return

        try:
            self._connection.close()
        except sqlite3.Error as exc:
            raise JobPersistenceError(
                f"Could not close job database: {exc}"
            ) from exc
        finally:
            self._closed = True

    def __enter__(self) -> "SQLiteJobRepository":
        self._ensure_open()
        return self

    def __exit__(self, exc_type, exc_value, traceback) -> None:
        self.close()
