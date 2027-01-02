
"""Persisted job lifecycle transitions and restart recovery."""

from uuid import UUID

from engine.contracts.job import JobStatus
from engine.contracts.job_lifecycle import (
    InvalidJobLifecycleDependencyError,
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
    def _translate_transition_error(operation):
        """Translate invalid job-state mutations into lifecycle errors."""
        try:
            return operation()
        except (TypeError, ValueError) as exc:
            raise JobLifecycleTransitionError(
                f"Lifecycle operation failed: {exc}"
            ) from exc

    def transition(
        self,
        job_id: UUID,
        new_status: JobStatus,
        failure_reason: str | None = None,
    ) -> ManagedJob:
        """Atomically transition a persisted job to an allowed next status."""
        return self._translate_transition_error(
            lambda: self._repository.transition(
                job_id,
                new_status,
                failure_reason=failure_reason,
            )
        )

    def request_cancellation(self, job_id: UUID) -> ManagedJob:
        """Atomically persist a cancellation request."""
        return self._translate_transition_error(
            lambda: self._repository.request_cancellation(job_id)
        )

    def acknowledge_cancellation(self, job_id: UUID) -> ManagedJob:
        """Atomically acknowledge a pending cancellation request."""
        return self._translate_transition_error(
            lambda: self._repository.acknowledge_cancellation(job_id)
        )

    def recover_interrupted_jobs(self) -> tuple[ManagedJob, ...]:
        """Mark interrupted jobs FAILED after an application restart.

        QUEUED jobs remain queued. Terminal jobs remain unchanged.
        Successfully recovered jobs are returned in repository order.
        """
        recovered: list[ManagedJob] = []

        for candidate in self._repository.list_all():
            if candidate.job.status not in self._INTERRUPTED_STATUSES:
                continue

            try:
                updated = self._repository.transition(
                    candidate.job.id,
                    JobStatus.FAILED,
                    failure_reason="interrupted_by_restart",
                )
            except ValueError:
                # The job may have changed state after list_all().
                # Do not overwrite a concurrently completed or cancelled job.
                continue

            recovered.append(updated)

        return tuple(recovered)
