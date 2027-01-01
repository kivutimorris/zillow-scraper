
"""Persisted job lifecycle transitions and restart recovery."""

from copy import deepcopy
from uuid import UUID

from engine.contracts.job import JobStatus
from engine.contracts.job_lifecycle import (
    InvalidJobLifecycleDependencyError,
    JobLifecycleRollbackError,
    JobLifecycleTransitionError,
)
from engine.contracts.job_management import ManagedJob
from engine.contracts.job_repository import JobRepository


class JobLifecycleService:
    """Manage persisted job transitions and interrupted-job recovery.

    Operations are synchronous. This service does not execute jobs,
    dispatch workers, or automatically resume interrupted work.
    """

    _INTERRUPTED_STATUSES = frozenset({
        JobStatus.PREPARING,
        JobStatus.RUNNING,
        JobStatus.PAUSED,
    })

    def __init__(self, *, repository: JobRepository) -> None:
        if not isinstance(repository, JobRepository):
            raise InvalidJobLifecycleDependencyError(
                "repository must implement the JobRepository contract"
            )

        self._repository = repository

    @staticmethod
    def _restore_job(job, snapshot) -> None:
        """Restore a mutable Job after a failed operation."""
        job.__dict__.clear()
        job.__dict__.update(deepcopy(snapshot.__dict__))

    def _persist_change(
        self,
        managed_job: ManagedJob,
        operation,
    ) -> ManagedJob:
        """Apply a mutation and persist it, restoring memory on failure."""
        job = managed_job.job
        snapshot = deepcopy(job)

        try:
            operation()
        except Exception as exc:
            try:
                self._restore_job(job, snapshot)
            except Exception as rollback_error:
                raise JobLifecycleRollbackError(
                    "Lifecycle operation failed and in-memory state "
                    "could not be restored"
                ) from rollback_error

            raise JobLifecycleTransitionError(
                f"Invalid job lifecycle operation: {exc}"
            ) from exc

        try:
            self._repository.update(managed_job)
        except Exception:
            try:
                self._restore_job(job, snapshot)
            except Exception as rollback_error:
                raise JobLifecycleRollbackError(
                    "Job persistence failed and in-memory state "
                    "could not be restored"
                ) from rollback_error
            raise

        return managed_job

    def transition(
        self,
        job_id: UUID,
        new_status: JobStatus,
    ) -> ManagedJob:
        """Transition a persisted job to an allowed next status."""
        managed_job = self._repository.get(job_id)

        return self._persist_change(
            managed_job,
            lambda: managed_job.job.transition_to(new_status),
        )

    def request_cancellation(self, job_id: UUID) -> ManagedJob:
        """Persist a cancellation request without changing job status."""
        managed_job = self._repository.get(job_id)

        return self._persist_change(
            managed_job,
            managed_job.job.request_cancellation,
        )

    def acknowledge_cancellation(self, job_id: UUID) -> ManagedJob:
        """Persist acknowledgement of a pending cancellation request."""
        managed_job = self._repository.get(job_id)

        return self._persist_change(
            managed_job,
            managed_job.job.acknowledge_cancellation,
        )

    def recover_interrupted_jobs(self) -> tuple[ManagedJob, ...]:
        """Mark interrupted jobs FAILED after an application restart.

        QUEUED jobs remain queued. Terminal jobs remain unchanged.
        Successfully recovered jobs are returned in repository order.
        """
        recovered: list[ManagedJob] = []

        for managed_job in self._repository.list_all():
            if managed_job.job.status not in self._INTERRUPTED_STATUSES:
                continue

            self._persist_change(
                managed_job,
                lambda job=managed_job.job: job.transition_to(
                    JobStatus.FAILED,
                    failure_reason="interrupted_by_restart",
                ),
            )
            recovered.append(managed_job)

        return tuple(recovered)

    def transition(
        self,
        job_id: UUID,
        new_status: JobStatus,
        failure_reason: str | None = None,
    ) -> ManagedJob:
        managed_job = self._repository.get(job_id)

        return self._persist_change(
        managed_job,
        lambda: managed_job.job.transition_to(
            new_status,
            failure_reason=failure_reason,
        ),
    )