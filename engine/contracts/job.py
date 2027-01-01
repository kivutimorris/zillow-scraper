
"""Shared job contract for Property Data Studio."""

from dataclasses import asdict, dataclass
from datetime import datetime, timedelta, timezone
from enum import Enum
from typing import Any
from uuid import UUID, uuid4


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



ALLOWED_TRANSITIONS = {
    JobStatus.QUEUED: {
        JobStatus.PREPARING,
        JobStatus.CANCELLED,
    },
    JobStatus.PREPARING: {
        JobStatus.RUNNING,
        JobStatus.PAUSED,
        JobStatus.FAILED,
        JobStatus.CANCELLED,
    },
    JobStatus.RUNNING: {
        JobStatus.PAUSED,
        JobStatus.COMPLETED,
        JobStatus.FAILED,
        JobStatus.CANCELLED,
    },
    JobStatus.PAUSED: {
        JobStatus.RUNNING,
        JobStatus.FAILED,
        JobStatus.CANCELLED,
    },
    JobStatus.COMPLETED: set(),
    JobStatus.FAILED: set(),
    JobStatus.CANCELLED: set(),
}


@dataclass
class Job:
    """Application-independent representation of a scraping job."""

    category: JobCategory
    mode: JobMode = JobMode.LOCAL
    id: UUID | None = None
    status: JobStatus = JobStatus.QUEUED
    total_items: int = 0
    processed_items: int = 0
    created_at: datetime | None = None
    updated_at: datetime | None = None
    cancellation_requested: bool = False

    def __post_init__(self) -> None:
        if not isinstance(self.category, JobCategory):
            raise ValueError("category must be a JobCategory")

        if not isinstance(self.mode, JobMode):
            raise ValueError("mode must be a JobMode")

        if not isinstance(self.status, JobStatus):
            raise ValueError("status must be a JobStatus")

        if self.id is None:
            self.id = uuid4()
        elif not isinstance(self.id, UUID):
            raise ValueError("id must be a UUID")

        if self.created_at is None:
            self.created_at = datetime.now(timezone.utc)

        if self.updated_at is None:
            self.updated_at = self.created_at

        self.validate()

    def validate(self) -> None:
        """Validate job identity and progress values."""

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

        if self.created_at is None or self.updated_at is None:
            raise ValueError("job timestamps are required")

        if not isinstance(self.created_at, datetime):
            raise ValueError("created_at must be a datetime")

        if not isinstance(self.updated_at, datetime):
            raise ValueError("updated_at must be a datetime")

        if self.updated_at < self.created_at:
            raise ValueError("updated_at cannot precede created_at")

        if not isinstance(self.cancellation_requested, bool):
            raise ValueError("cancellation_requested must be a boolean")

    def _touch(self) -> None:
        """Refresh updated_at while keeping timestamps monotonic."""

        now = datetime.now(timezone.utc)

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

    def transition_to(self, new_status: JobStatus) -> None:
        """Move the job to an allowed next status."""

        if not isinstance(new_status, JobStatus):
            raise ValueError("new_status must be a JobStatus")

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
        data["created_at"] = self.created_at.isoformat()
        data["updated_at"] = self.updated_at.isoformat()
        data["progress"] = self.progress

        return data
