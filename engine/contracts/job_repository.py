"""Contracts for persistent managed-job storage."""

from typing import Protocol, runtime_checkable
from uuid import UUID

from engine.contracts.job_management import ManagedJob


class JobRepositoryError(Exception):
    """Base exception for job repository operations."""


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

    def close(self) -> None:
        """Release repository resources."""
        ...
