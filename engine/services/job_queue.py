"""In-memory FIFO queue for managed jobs.

This service owns queue membership and ordering only.
It does not persist jobs, change job status, or dispatch workers.
"""

from uuid import UUID

from engine.contracts.job import JobStatus
from engine.contracts.job_management import ManagedJob
from engine.contracts.job_queue import (
    DuplicateJobIdError,
    InvalidManagedJobError,
    InvalidQueuePositionError,
    JobNotFoundError,
    JobNotQueuedError,
)


class JobQueueService:
    """Manage queued jobs using UUID identity and FIFO ordering."""

    def __init__(self) -> None:
        self._jobs_by_id: dict[UUID, ManagedJob] = {}
        self._ordered_ids: list[UUID] = []

    def enqueue(self, managed_job: ManagedJob) -> None:
        """Append a valid QUEUED job to the back of the queue."""

        if not isinstance(managed_job, ManagedJob):
            raise InvalidManagedJobError(
                "managed_job must be a ManagedJob"
            )

        try:
            managed_job.job.validate()
        except ValueError as exc:
            raise InvalidManagedJobError(
                f"managed_job contains an invalid Job: {exc}"
            ) from exc

        if managed_job.job.status != JobStatus.QUEUED:
            raise JobNotQueuedError(
                "Only QUEUED jobs can be added to the queue"
            )

        job_id = managed_job.job.id

        if job_id in self._jobs_by_id:
            raise DuplicateJobIdError(
                f"Job ID is already in the queue: {job_id}"
            )

        self._jobs_by_id[job_id] = managed_job
        self._ordered_ids.append(job_id)

    def remove(self, job_id: UUID) -> ManagedJob:
        """Remove and return a queued job without mutating its record."""

        if not isinstance(job_id, UUID):
            raise JobNotFoundError("job_id must be a UUID")
        
        if job_id not in self._jobs_by_id:
            raise JobNotFoundError(
                f"Job ID is not in the queue: {job_id}"
            )

        managed_job = self._jobs_by_id.pop(job_id)
        self._ordered_ids.remove(job_id)

        return managed_job

    def reorder(self, job_id: UUID, new_position: int) -> None:
        """Move a queued job to a zero-based position."""

        if not isinstance(job_id, UUID):
            raise JobNotFoundError("job_id must be a UUID")

        if job_id not in self._jobs_by_id:
            raise JobNotFoundError(
                f"Job ID is not in the queue: {job_id}"
            )

        if (
            isinstance(new_position, bool)
            or not isinstance(new_position, int)
            or not 0 <= new_position < len(self._ordered_ids)
        ):
            raise InvalidQueuePositionError(
                "new_position must be an integer within the queue bounds"
            )

        current_position = self._ordered_ids.index(job_id)

        if current_position == new_position:
            return

        self._ordered_ids.pop(current_position)
        self._ordered_ids.insert(new_position, job_id)

    def peek(self) -> ManagedJob | None:
        """Return the next job without removing it."""

        if not self._ordered_ids:
            return None

        return self._jobs_by_id[self._ordered_ids[0]]

    def list_jobs(self) -> tuple[ManagedJob, ...]:
        """Return an immutable snapshot of the current queue order."""

        return tuple(
            self._jobs_by_id[job_id]
            for job_id in self._ordered_ids
        )