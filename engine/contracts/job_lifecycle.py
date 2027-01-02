"""Contracts for managing persisted job execution lifecycles."""

from typing import Protocol, runtime_checkable
from uuid import UUID

from engine.contracts.job import JobStatus
from engine.contracts.job_management import ManagedJob


class JobLifecycleError(Exception):
    """Base exception for job lifecycle operations."""


class InvalidJobLifecycleDependencyError(JobLifecycleError):
    """Raised when a required lifecycle dependency is invalid."""


class JobLifecycleTransitionError(JobLifecycleError):
    """Raised when a lifecycle transition cannot be performed."""


class JobLifecycleRollbackError(JobLifecycleError):
    """Raised when a failed operation cannot restore its prior state."""


@runtime_checkable
class JobLifecycle(Protocol):
    """Interface for managing persisted job execution states."""

    def transition(
        self,
        job_id: UUID,
        new_status: JobStatus,
        failure_reason: str | None = None,
    ) -> ManagedJob:
        """Transition a persisted job to an allowed next status."""
        ...

    def request_cancellation(self, job_id: UUID) -> ManagedJob:
        """Request cancellation without immediately changing job status."""
        ...

    def acknowledge_cancellation(self, job_id: UUID) -> ManagedJob:
        """Acknowledge a pending cancellation request."""
        ...

    def recover_interrupted_jobs(self) -> tuple[ManagedJob, ...]:
        """Reconcile persisted PREPARING, RUNNING, and PAUSED jobs."""
        ...
