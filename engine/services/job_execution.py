"""Sequential orchestration of persisted managed-job execution."""

from uuid import UUID

from engine.contracts.job import JobStatus
from engine.contracts.job_execution import (
    InvalidJobExecutionDependencyError,
    JobExecution,
    JobExecutionConflictError,
    JobExecutorError,
    JobExecutorProvider,
)
from engine.contracts.job_lifecycle import JobLifecycle
from engine.contracts.job_management import ManagedJob
from engine.contracts.job_repository import JobRepository


class _JobExecutionContext:
    """Live execution context backed by the persisted job repository."""

    def __init__(
        self,
        *,
        job_id: UUID,
        repository: JobRepository,
    ) -> None:
        self._job_id = job_id
        self._repository = repository

    @property
    def cancellation_requested(self) -> bool:
        """Read the latest persisted cancellation state."""
        managed_job = self._repository.get(self._job_id)
        return managed_job.job.cancellation_requested

    def report_progress(
        self,
        *,
        total_items: int,
        processed_items: int,
    ) -> None:
        """Validate and persist progress for the running job."""

        if (
            isinstance(total_items, bool)
            or not isinstance(total_items, int)
            or total_items < 0
        ):
            raise ValueError(
                "total_items must be a non-negative integer"
            )

        if (
            isinstance(processed_items, bool)
            or not isinstance(processed_items, int)
            or processed_items < 0
        ):
            raise ValueError(
                "processed_items must be a non-negative integer"
            )

        if processed_items > total_items:
            raise ValueError(
                "processed_items cannot exceed total_items"
            )

        managed_job = self._repository.get(self._job_id)
        job = managed_job.job

        if job.status != JobStatus.RUNNING:
            raise ValueError(
                "Progress can only be reported while the job is running"
            )

        if processed_items < job.processed_items:
            raise ValueError(
                "processed_items cannot decrease"
            )

        # Set the total before calling update_progress because the Job
        # contract validates processed_items against total_items.
        job.total_items = total_items
        job.update_progress(processed_items)

        self._repository.update(managed_job)


class JobExecutionService:
    """Coordinate sequential execution of persisted queued jobs."""

    def __init__(
        self,
        *,
        repository: JobRepository,
        lifecycle: JobLifecycle,
        executor_provider: JobExecutorProvider,
    ) -> None:
        if not isinstance(repository, JobRepository):
            raise InvalidJobExecutionDependencyError(
                "repository must implement the JobRepository contract"
            )

        required_lifecycle_methods = (
            "transition",
            "request_cancellation",
            "acknowledge_cancellation",
        )

        if not all(
            callable(getattr(lifecycle, method, None))
            for method in required_lifecycle_methods
        ):
            raise InvalidJobExecutionDependencyError(
                "lifecycle must provide the required job lifecycle operations"
            )

        if not isinstance(executor_provider, JobExecutorProvider):
            raise InvalidJobExecutionDependencyError(
                "executor_provider must implement the "
                "JobExecutorProvider contract"
            )

        self._repository = repository
        self._lifecycle = lifecycle
        self._executor_provider = executor_provider

    def execute(self, job_id: UUID) -> ManagedJob:
        """Execute one persisted queued job."""

        if not isinstance(job_id, UUID):
            raise TypeError("job_id must be a UUID")

        managed_job = self._repository.get(job_id)

        if managed_job.job.status != JobStatus.QUEUED:
            raise JobExecutionConflictError(
                f"Job {job_id} cannot be executed because its status is "
                f"{managed_job.job.status.value!r}, not 'queued'"
            )

        # The lifecycle service owns all status transitions.
        self._lifecycle.transition(
            job_id,
            JobStatus.PREPARING,
        )

        managed_job = self._lifecycle.transition(
            job_id,
            JobStatus.RUNNING,
        )

        context = _JobExecutionContext(
            job_id=job_id,
            repository=self._repository,
        )

        try:
            executor = self._executor_provider.get_executor(
                category=managed_job.job.category,
                mode=managed_job.job.mode,
            )

            executor.execute(managed_job, context)

        except Exception as exc:
            failure_reason = str(exc).strip()

            if not failure_reason:
                failure_reason = type(exc).__name__

            # Preserve progress already reported by the executor.
            # The lifecycle service performs the FAILED transition.
            try:
                self._lifecycle.transition(
                    job_id,
                    JobStatus.FAILED,
                    failure_reason=failure_reason,
                )
            except Exception as lifecycle_error:
                raise JobExecutorError(
                    f"Executor failed for job {job_id}, and the job "
                    "could not be marked as failed"
                ) from lifecycle_error

            raise JobExecutorError(
                f"Executor failed for job {job_id}: {failure_reason}"
            ) from exc

        # Re-read cancellation state after the executor returns. A request
        # may have been made while the executor was running.
        if context.cancellation_requested:
            return self._lifecycle.acknowledge_cancellation(job_id)

        return self._lifecycle.transition(
            job_id,
            JobStatus.COMPLETED,
        )

    def execute_next(self) -> ManagedJob | None:
        """Execute the oldest queued job, or return None when the queue is empty."""

        for managed_job in self._repository.list_all():
            if managed_job.job.status == JobStatus.QUEUED:
                return self.execute(managed_job.job.id)

        return None
