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
from engine.contracts.job_repository import (
    JobCancellationConflictError,
    JobClaimConflictError,
    JobRepository,
)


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
        """Validate and atomically persist execution progress."""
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

        self._repository.update_progress(
            self._job_id,
            total_items=total_items,
            processed_items=processed_items,
        )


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
        """Atomically claim and execute one persisted queued job."""
        if not isinstance(job_id, UUID):
            raise TypeError("job_id must be a UUID")

        try:
            managed_job = self._repository.claim_queued(job_id)
        except JobClaimConflictError as exc:
            raise JobExecutionConflictError(
                f"Job {job_id} cannot be claimed for execution"
            ) from exc

        # claim_queued() atomically moves QUEUED to PREPARING.
        context = _JobExecutionContext(
            job_id=job_id,
            repository=self._repository,
        )

        try:
            # Include PREPARING -> RUNNING in the protected execution
            # boundary. If this transition fails, the exception handler
            # attempts to persist a FAILED state rather than leaving the
            # job stranded in PREPARING.
            managed_job = self._lifecycle.transition(
                job_id,
                JobStatus.RUNNING,
            )

            executor = self._executor_provider.get_executor(
                category=managed_job.job.category,
                mode=managed_job.job.mode,
            )

            executor.execute(managed_job, context)

        except Exception as exc:
            failure_reason = str(exc).strip()

            if not failure_reason:
                failure_reason = type(exc).__name__

            # A persisted cancellation request takes precedence over an
            # executor exception. This covers executors that stop by
            # raising after observing a cancellation request.
            try:
                latest_job = self._repository.get(job_id)

                if latest_job.job.cancellation_requested:
                    return self._lifecycle.acknowledge_cancellation(
                        job_id
                    )

            except Exception as cancellation_error:
                raise JobExecutorError(
                    f"Execution failed for job {job_id}, and its "
                    "cancellation state could not be reconciled"
                ) from cancellation_error

            # No cancellation is pending: preserve the normal failure
            # behavior and any progress already reported by the executor.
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

        # Completion and cancellation are competing atomic repository
        # operations. If cancellation committed first, completion fails
        # with JobCancellationConflictError and cancellation is acknowledged.
        try:
            return self._lifecycle.transition(
                job_id,
                JobStatus.COMPLETED,
            )
        except JobCancellationConflictError:
            return self._lifecycle.acknowledge_cancellation(job_id)

    def execute_next(self) -> ManagedJob | None:
        """Execute the oldest queued job, or return None when the queue is empty."""
        for managed_job in self._repository.list_all():
            if managed_job.job.status == JobStatus.QUEUED:
                return self.execute(managed_job.job.id)

        return None
