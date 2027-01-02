"""Contracts for persistent managed-job storage."""

from typing import Protocol, runtime_checkable
from uuid import UUID

from engine.contracts.job import JobStatus
from engine.contracts.job_management import ManagedJob


class JobRepositoryError(Exception):
    """Base exception for job repository operations."""


class JobRepositoryConflictError(JobRepositoryError):
    """Base exception for conflicting atomic repository operations."""


class JobClaimConflictError(JobRepositoryConflictError):
    """Raised when a job cannot be atomically claimed for execution."""


class JobCancellationConflictError(JobRepositoryConflictError):
    """Raised when a pending cancellation prevents job completion."""


class DuplicatePersistedJobError(JobRepositoryError):
    """Raised when creating a job whose ID already exists."""


class PersistedJobNotFoundError(JobRepositoryError):
    """Raised when a requested persisted job does not exist."""


class InvalidManagedJobForPersistenceError(JobRepositoryError):
    """Raised when a ManagedJob cannot be persisted."""


class CorruptJobRecordError(JobRepositoryError):
    """Raised when a stored record cannot be reconstructed."""


class JobPersistenceError(JobRepositoryError):
    """Raised when the underlying storage operation fails."""


@runtime_checkable
class JobRepository(Protocol):
    """Interface implemented by persistent managed-job repositories."""

    def create(self, managed_job: ManagedJob) -> None:
        """Persist a new job without replacing an existing record."""
        ...

    def get(self, job_id: UUID) -> ManagedJob:
        """Retrieve one persisted job by UUID."""
        ...

    def update(self, managed_job: ManagedJob) -> None:
        """Update an existing job without creating a new record."""
        ...

    def list_all(self) -> tuple[ManagedJob, ...]:
        """Return all persisted jobs in creation order."""
        ...

    def claim_queued(self, job_id: UUID) -> ManagedJob:
        """Atomically claim a queued job by transitioning it to PREPARING.

        Raises JobClaimConflictError if the job is no longer QUEUED.
        """
        ...

    def transition(
        self,
        job_id: UUID,
        new_status: JobStatus,
        failure_reason: str | None = None,
    ) -> ManagedJob:
        """Atomically transition a job using its latest persisted state.

        Raises JobCancellationConflictError when a pending cancellation
        prevents a transition to COMPLETED.
        """
        ...

    def update_progress(
        self,
        job_id: UUID,
        *,
        total_items: int | None,
        processed_items: int,
    ) -> ManagedJob:
        """Atomically update progress without overwriting cancellation state."""
        ...

    def request_cancellation(self, job_id: UUID) -> ManagedJob:
        """Atomically request cancellation for a non-terminal job."""
        ...

    def acknowledge_cancellation(self, job_id: UUID) -> ManagedJob:
        """Atomically acknowledge a pending cancellation request."""
        ...

    def close(self) -> None:
        """Release repository resources."""
        ...
