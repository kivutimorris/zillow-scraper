"""Orchestrate job management, SQLite persistence, and queue membership.

The coordinator does not execute jobs or dispatch workers. Queue ordering is
currently in-memory only because the repository contract has no queue-position
field. A restart restores QUEUED jobs in repository creation order.
"""

from uuid import UUID

from engine.contracts.job import JobCategory, JobMode, JobStatus
from engine.contracts.job_coordinator import (
    InvalidJobCoordinatorDependencyError,
    JobCoordinatorRollbackError,
)
from engine.contracts.job_management import (
    JobConfigurationSnapshot,
    ManagedJob,
)
from engine.contracts.job_queue import JobNotFoundError, JobNotQueuedError
from engine.contracts.job_repository import JobRepository
from engine.services.job_management import JobManagementService
from engine.services.job_queue import JobQueueService


class JobCoordinatorService:
    """Coordinate creation, persistence, and in-memory queue membership.

    Operations are synchronous and intended to be called from the application
    layer. This service does not provide cross-thread locking.
    """

    def __init__(
        self,
        *,
        repository: JobRepository,
        queue: JobQueueService | None = None,
        management: JobManagementService | None = None,
    ) -> None:
        if not isinstance(repository, JobRepository):
            raise InvalidJobCoordinatorDependencyError(
                "repository must implement the JobRepository contract"
            )

        if queue is None:
            queue = JobQueueService()
        if management is None:
            management = JobManagementService()

        required_queue_methods = (
            "enqueue",
            "remove",
            "reorder",
            "list_jobs",
        )
        if any(
            not callable(getattr(queue, method, None))
            for method in required_queue_methods
        ):
            raise InvalidJobCoordinatorDependencyError(
                "queue must provide enqueue, remove, reorder, and list_jobs"
            )

        required_management_methods = ("create_initial_job",)
        if any(
            not callable(getattr(management, method, None))
            for method in required_management_methods
        ):
            raise InvalidJobCoordinatorDependencyError(
                "management must provide create_initial_job"
            )

        self._repository = repository
        self._queue = queue
        self._management = management

    @property
    def queue(self) -> JobQueueService:
        """Expose the queue service for read-only application inspection."""
        return self._queue

    def create_and_enqueue(
        self,
        *,
        category: JobCategory,
        mode: JobMode,
        configuration: JobConfigurationSnapshot,
    ) -> ManagedJob:
        """Create an initial job and persist it before returning success.

        Queue insertion happens first so a persistence failure can be
        compensated by removing the in-memory queue entry. The repository
        performs the durable write before this method reports success.
        """
        managed_job = self._management.create_initial_job(
            category=category,
            mode=mode,
            configuration=configuration,
        )

        self._queue.enqueue(managed_job)

        try:
            self._repository.create(managed_job)
        except Exception:
            try:
                self._queue.remove(managed_job.job.id)
            except Exception as rollback_error:
                raise JobCoordinatorRollbackError(
                    "Job persistence failed and the queue entry could not "
                    "be rolled back"
                ) from rollback_error
            raise

        return managed_job

    def enqueue_persisted(self, job_id: UUID) -> ManagedJob:
        """Add an existing persisted QUEUED job to the in-memory queue."""
        managed_job = self._repository.get(job_id)
        self._queue.enqueue(managed_job)
        return managed_job

    def remove_queued_job(self, job_id: UUID) -> ManagedJob:
        """Cancel and dequeue a job while retaining its persisted history.

        The persisted record is loaded independently so the queued in-memory
        object is not mutated before the database update succeeds. If that
        update fails, the removed queue item is restored to its old position.
        """
        current_queue = self._queue.list_jobs()
        original_position = next(
            (
                index
                for index, item in enumerate(current_queue)
                if item.job.id == job_id
            ),
            None,
        )

        if original_position is None:
            raise JobNotFoundError(
                f"Job ID is not in the queue: {job_id}"
            )

        persisted_job = self._repository.get(job_id)

        if persisted_job.job.status != JobStatus.QUEUED:
            raise JobNotQueuedError(
                "Only QUEUED jobs can be removed from the queue"
            )

        persisted_job.job.request_cancellation()
        persisted_job.job.acknowledge_cancellation()

        removed_job = self._queue.remove(job_id)

        try:
            self._repository.update(persisted_job)
        except Exception:
            try:
                self._queue.enqueue(removed_job)
                self._queue.reorder(job_id, original_position)
            except Exception as rollback_error:
                raise JobCoordinatorRollbackError(
                    "Job cancellation persistence failed and the queue "
                    "position could not be restored"
                ) from rollback_error
            raise

        return persisted_job

    def reorder_queued_job(
        self,
        job_id: UUID,
        new_position: int,
    ) -> None:
        """Reorder a job in memory.

        The current repository schema does not persist queue positions, so
        this order is not guaranteed to survive an application restart.
        """
        self._queue.reorder(job_id, new_position)

    def restore_queued_jobs(self) -> tuple[ManagedJob, ...]:
        """Restore persisted QUEUED jobs not already present in the queue.

        Restoration is idempotent. If an enqueue fails partway through, jobs
        added by this invocation are removed in reverse order.
        """
        existing_ids = {
            managed_job.job.id
            for managed_job in self._queue.list_jobs()
        }
        restored: list[ManagedJob] = []

        try:
            for managed_job in self._repository.list_all():
                if managed_job.job.status != JobStatus.QUEUED:
                    continue

                if managed_job.job.id in existing_ids:
                    continue

                self._queue.enqueue(managed_job)
                restored.append(managed_job)
                existing_ids.add(managed_job.job.id)

        except Exception:
            rollback_errors = []
            for managed_job in reversed(restored):
                try:
                    self._queue.remove(managed_job.job.id)
                except Exception as rollback_error:
                    rollback_errors.append(rollback_error)

            if rollback_errors:
                raise JobCoordinatorRollbackError(
                    "Queue restoration failed and one or more added entries "
                    "could not be rolled back"
                ) from rollback_errors[0]
            raise

        return tuple(restored)
