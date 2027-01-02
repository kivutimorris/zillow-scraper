"""Contracts for orchestrating managed job execution."""

from typing import Protocol, runtime_checkable
from uuid import UUID

from engine.contracts.job import JobCategory, JobMode
from engine.contracts.job_management import ManagedJob


class JobExecutionError(Exception):
    """Base exception for job execution orchestration errors."""


class InvalidJobExecutionDependencyError(JobExecutionError):
    """Raised when an execution dependency is invalid."""


class JobExecutionConflictError(JobExecutionError):
    """Raised when a job cannot be claimed for execution."""


class JobExecutorError(JobExecutionError):
    """Raised when an executor fails to process a job."""


class JobExecutionContext(Protocol):
    """Execution callbacks exposed to a job executor."""

    @property
    def cancellation_requested(self) -> bool:
        """Return whether cancellation has been requested."""
        ...

    def report_progress(
        self,
        *,
        total_items: int,
        processed_items: int,
    ) -> None:
        """Report the current execution progress."""
        ...


@runtime_checkable
class JobExecutor(Protocol):
    """Interface implemented by concrete job executors."""

    def execute(
        self,
        managed_job: ManagedJob,
        context: JobExecutionContext,
    ) -> None:
        """Execute the work represented by a managed job."""
        ...


@runtime_checkable
class JobExecutorProvider(Protocol):
    """Resolve an executor for a job category and execution mode."""

    def get_executor(
        self,
        *,
        category: JobCategory,
        mode: JobMode,
    ) -> JobExecutor:
        """Return the executor responsible for the requested job."""
        ...


@runtime_checkable
class JobExecution(Protocol):
    """Public interface for sequential job execution orchestration."""

    def execute(self, job_id: UUID) -> ManagedJob:
        """Execute one specific persisted queued job."""
        ...

    def execute_next(self) -> ManagedJob | None:
        """Execute the next queued job in FIFO order, or return None if empty."""
        ...
