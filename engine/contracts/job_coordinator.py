"""Contracts for coordinating job creation, persistence, and queue membership."""

from typing import Protocol, runtime_checkable
from uuid import UUID

from engine.contracts.job import JobCategory, JobMode
from engine.contracts.job_management import (
    JobConfigurationSnapshot,
    ManagedJob,
)


class JobCoordinatorError(Exception):
    """Base exception for job coordination errors."""


class InvalidJobCoordinatorDependencyError(JobCoordinatorError):
    """Raised when a required coordinator dependency is invalid."""


class JobCoordinatorRollbackError(JobCoordinatorError):
    """Raised when a failed operation cannot fully restore prior state."""


@runtime_checkable
class JobCoordinator(Protocol):
    """Public interface for coordinating persisted jobs and queue membership."""

    def create_and_enqueue(
        self,
        *,
        category: JobCategory,
        mode: JobMode,
        configuration: JobConfigurationSnapshot,
    ) -> ManagedJob:
        """Create, persist, and enqueue a new initial job."""
        ...

    def enqueue_persisted(self, job_id: UUID) -> ManagedJob:
        """Enqueue an existing persisted job if it is still QUEUED."""
        ...

    def remove_queued_job(self, job_id: UUID) -> ManagedJob:
        """Cancel a queued job, persist that state, and remove it from memory."""
        ...

    def reorder_queued_job(self, job_id: UUID, new_position: int) -> None:
        """Change the in-memory queue position of a queued job."""
        ...

    def restore_queued_jobs(self) -> tuple[ManagedJob, ...]:
        """Restore persisted QUEUED jobs missing from the in-memory queue."""
        ...
