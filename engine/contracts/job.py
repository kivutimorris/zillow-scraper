"""Shared job contract for Property Data Studio."""

from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta, timezone
from enum import Enum
from typing import Any
from uuid import UUID, uuid4
from types import MappingProxyType

def utc_now() -> datetime:
    """Return the current timezone-aware UTC datetime."""
    return datetime.now(timezone.utc)


class JobStatus(str, Enum):
    QUEUED = "queued"
    PREPARING = "preparing"
    RUNNING = "running"
    PAUSED = "paused"
    COMPLETED = "completed"
    FAILED = "failed"
    CANCELLED = "cancelled"


class JobMode(str, Enum):
    LOCAL = "local"
    CLOUD = "cloud"


class JobCategory(str, Enum):
    SALE = "sale"
    RENT = "rent"
    SOLD = "sold"


class JobCreationType(str, Enum):
    INITIAL = "initial"
    RETRY = "retry"
    RUN_AGAIN = "run_again"
    EDIT = "edit"

ALLOWED_TRANSITIONS = MappingProxyType({
    JobStatus.QUEUED: frozenset({
        JobStatus.PREPARING,
        JobStatus.CANCELLED,
    }),
    JobStatus.PREPARING: frozenset({
        JobStatus.RUNNING,
        JobStatus.PAUSED,
        JobStatus.FAILED,
        JobStatus.CANCELLED,
    }),
    JobStatus.RUNNING: frozenset({
        JobStatus.PAUSED,
        JobStatus.COMPLETED,
        JobStatus.FAILED,
        JobStatus.CANCELLED,
    }),
    JobStatus.PAUSED: frozenset({
        JobStatus.RUNNING,
        JobStatus.FAILED,
        JobStatus.CANCELLED,
    }),
    JobStatus.COMPLETED: frozenset(),
    JobStatus.FAILED: frozenset(),
    JobStatus.CANCELLED: frozenset(),
})


@dataclass
class Job:
    """Application-independent representation of one job execution."""

    category: JobCategory
    mode: JobMode
    status: JobStatus

    id: UUID = field(default_factory=uuid4)

    total_items: int = 0
    processed_items: int = 0
    cancellation_requested: bool = False

    created_at: datetime = field(default_factory=utc_now)
    updated_at: datetime | None = None

    parent_job_id: UUID | None = None
    source_job_id: UUID | None = None
    attempt_number: int = 1
    creation_type: JobCreationType = JobCreationType.INITIAL
    failure_reason: str | None = None

    def __post_init__(self) -> None:
        """Initialize derived defaults and validate the job."""

        if self.updated_at is None:
            self.updated_at = self.created_at

        self.validate()

    def validate(self) -> None:
        """Validate job identity, execution metadata, and progress."""

        if not isinstance(self.category, JobCategory):
            raise ValueError("category must be a JobCategory")

        if not isinstance(self.mode, JobMode):
            raise ValueError("mode must be a JobMode")

        if not isinstance(self.status, JobStatus):
            raise ValueError("status must be a JobStatus")

        if not isinstance(self.id, UUID):
            raise ValueError("id must be a UUID")

        if not isinstance(self.creation_type, JobCreationType):
            raise ValueError("creation_type must be a JobCreationType")

        if (
            isinstance(self.attempt_number, bool)
            or not isinstance(self.attempt_number, int)
            or self.attempt_number < 1
        ):
            raise ValueError("attempt_number must be an integer >= 1")

        if (
            isinstance(self.total_items, bool)
            or not isinstance(self.total_items, int)
            or self.total_items < 0
        ):
            raise ValueError("total_items must be a non-negative integer")

        if (
            isinstance(self.processed_items, bool)
            or not isinstance(self.processed_items, int)
            or self.processed_items < 0
        ):
            raise ValueError(
                "processed_items must be a non-negative integer"
            )

        if self.processed_items > self.total_items:
            raise ValueError(
                "processed_items cannot exceed total_items"
            )

        if not isinstance(self.cancellation_requested, bool):
            raise ValueError("cancellation_requested must be a boolean")

        if (
            self.status == JobStatus.CANCELLED
            and not self.cancellation_requested
        ):
            raise ValueError(
                "CANCELLED jobs must have cancellation_requested=True"
            )

        if self.failure_reason is not None:
            if not isinstance(self.failure_reason, str):
                raise ValueError("failure_reason must be a string or None")

            if not self.failure_reason.strip():
                raise ValueError("failure_reason must not be empty or whitespace")

            if self.status != JobStatus.FAILED:
                raise ValueError(
                    "failure_reason is only allowed for FAILED jobs"
                )

        if self.created_at is None or not isinstance(
            self.created_at, datetime
        ):
            raise ValueError("created_at must be a datetime")

        if self.updated_at is None or not isinstance(
            self.updated_at, datetime
        ):
            raise ValueError("updated_at must be a datetime")

        if (
            self.created_at.tzinfo is None
            or self.created_at.utcoffset() is None
        ):
            raise ValueError("created_at must be timezone-aware")

        if (
            self.updated_at.tzinfo is None
            or self.updated_at.utcoffset() is None
        ):
            raise ValueError("updated_at must be timezone-aware")

        if self.updated_at < self.created_at:
            raise ValueError("updated_at cannot precede created_at")

        self._validate_lineage()

    def _validate_lineage(self) -> None:
        """Validate lineage fields that can be checked locally."""

        for field_name in ("parent_job_id", "source_job_id"):
            value = getattr(self, field_name)

            if value is not None and not isinstance(value, UUID):
                raise ValueError(f"{field_name} must be a UUID or None")

            if value == self.id:
                raise ValueError(f"{field_name} cannot reference the job itself")

        if self.creation_type == JobCreationType.INITIAL:
            if self.parent_job_id is not None:
                raise ValueError(
                    "INITIAL jobs cannot have a parent_job_id"
                )

            if self.source_job_id is not None:
                raise ValueError(
                    "INITIAL jobs cannot have a source_job_id"
                )

            if self.attempt_number != 1:
                raise ValueError(
                    "INITIAL jobs must have attempt_number 1"
                )

            return

        if self.parent_job_id is None:
            raise ValueError(
                f"{self.creation_type.value.upper()} jobs require parent_job_id"
            )

        if self.source_job_id is None:
            raise ValueError(
                f"{self.creation_type.value.upper()} jobs require source_job_id"
            )

        if self.creation_type == JobCreationType.RETRY:
            if self.attempt_number < 2:
                raise ValueError("RETRY jobs must have attempt_number >= 2")
        elif self.attempt_number != 1:
            raise ValueError(
                f"{self.creation_type.value.upper()} jobs must have "
                "attempt_number 1"
            )

    def _touch(self) -> None:
        """Refresh updated_at while keeping timestamps monotonic."""

        now = utc_now()

        if self.updated_at is not None and now <= self.updated_at:
            now = self.updated_at + timedelta(microseconds=1)

        self.updated_at = now

    @property
    def progress(self) -> float:
        """Return completion percentage from 0 to 100."""

        if self.total_items == 0:
            return 0.0

        return round(
            (self.processed_items / self.total_items) * 100,
            2,
        )

       
    def transition_to(
        self,
        new_status: JobStatus,
        failure_reason: str | None = None,
    ) -> None:
        """Move the job to an allowed next status."""

        self.validate()

        if not isinstance(new_status, JobStatus):
            raise ValueError("new_status must be a JobStatus")

        if failure_reason is not None:
            if not isinstance(failure_reason, str):
                raise ValueError("failure_reason must be a string or None")

            if not failure_reason.strip():
                raise ValueError(
                    "failure_reason must not be empty or whitespace"
                )

            if new_status != JobStatus.FAILED:
                raise ValueError(
                    "failure_reason can only be supplied when transitioning "
                    "to FAILED"
                )

        if new_status not in ALLOWED_TRANSITIONS[self.status]:
            raise ValueError(
                f"Invalid job status transition: "
                f"{self.status.value} -> {new_status.value}"
            )

        if (
            new_status == JobStatus.CANCELLED
            and not self.cancellation_requested
        ):
            raise ValueError(
                "Cancellation must be requested before cancellation "
                "can be acknowledged"
            )

        self.status = new_status

        if new_status == JobStatus.FAILED:
            self.failure_reason = failure_reason
            self.cancellation_requested = False

        self._touch()

    def update_progress(self, processed_items: int) -> None:
        """Update progress for a running job."""

        if self.status != JobStatus.RUNNING:
            raise ValueError("Progress can only be updated while running")

        if (
            isinstance(processed_items, bool)
            or not isinstance(processed_items, int)
        ):
            raise ValueError("processed_items must be an integer")

        if processed_items < self.processed_items:
            raise ValueError("processed_items cannot decrease")

        if processed_items > self.total_items:
            raise ValueError("processed_items cannot exceed total_items")

        self.processed_items = processed_items
        self._touch()

    def request_cancellation(self) -> None:
        """Request cancellation without changing the job status."""

        if self.status in {
            JobStatus.COMPLETED,
            JobStatus.FAILED,
            JobStatus.CANCELLED,
        }:
            raise ValueError(
                "Cannot request cancellation for a terminal job"
            )

        if self.cancellation_requested:
            return

        self.cancellation_requested = True
        self._touch()

    def acknowledge_cancellation(self) -> None:
        """Acknowledge a cancellation request and cancel the job."""

        if not self.cancellation_requested:
            raise ValueError("No cancellation request is pending")

        self.transition_to(JobStatus.CANCELLED)

    def to_dict(self) -> dict[str, Any]:
        """Serialize the job into JSON-compatible values."""

        data = asdict(self)

        data["id"] = str(self.id)
        data["category"] = self.category.value
        data["mode"] = self.mode.value
        data["status"] = self.status.value
        data["creation_type"] = self.creation_type.value

        data["parent_job_id"] = (
            str(self.parent_job_id)
            if self.parent_job_id is not None
            else None
        )
        data["source_job_id"] = (
            str(self.source_job_id)
            if self.source_job_id is not None
            else None
        )

        data["created_at"] = self.created_at.isoformat()
        data["updated_at"] = self.updated_at.isoformat()
        data["progress"] = self.progress

        return data