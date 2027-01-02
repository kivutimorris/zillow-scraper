"""Concurrency-safety tests for managed job execution."""

from threading import Barrier, Event, Lock, Thread, current_thread

import pytest

from engine.contracts.job import Job, JobCategory, JobMode, JobStatus
from engine.contracts.job_execution import JobExecutionConflictError
from engine.contracts.job_management import (
    JobConfigurationSnapshot,
    ManagedJob,
)
from engine.services.job_execution import JobExecutionService
from engine.services.job_lifecycle import JobLifecycleService
from engine.services.job_repository import SQLiteJobRepository


class ThreadLocalSQLiteRepository:
    """Give each thread its own SQLite connection to a shared database."""

    def __init__(self, database_path):
        self.database_path = database_path
        self.local = __import__("threading").local()
        self.connections = []
        self.connections_lock = Lock()
        self.read_barrier = None

    def _repository(self):
        repository = getattr(self.local, "repository", None)

        if repository is None:
            repository = SQLiteJobRepository(self.database_path)
            self.local.repository = repository

            with self.connections_lock:
                self.connections.append(repository)

        return repository

    def create(self, managed_job):
        return self._repository().create(managed_job)

    def get(self, job_id):
        result = self._repository().get(job_id)

        barrier = self.read_barrier
        if (
            barrier is not None
            and current_thread().name in {"progress-writer", "cancel-writer"}
        ):
            barrier.wait(timeout=5)

        return result

    def update(self, managed_job):
        return self._repository().update(managed_job)

    def list_all(self):
        return self._repository().list_all()

    def close_current_thread(self):
        repository = getattr(self.local, "repository", None)

        if repository is not None:
            repository.close()
            self.local.repository = None

    def close(self):
        self.close_current_thread()


class RecordingExecutor:
    def __init__(self, callback=None):
        self.callback = callback
        self.calls = []
        self.lock = Lock()

    def execute(self, managed_job, context):
        with self.lock:
            self.calls.append(managed_job.job.id)

        if self.callback is not None:
            self.callback(managed_job, context)


class RecordingProvider:
    def __init__(self, executor):
        self.executor = executor

    def get_executor(self, *, category, mode):
        return self.executor


def make_managed_job():
    return ManagedJob(
        job=Job(
            category=JobCategory.SALE,
            mode=JobMode.LOCAL,
            status=JobStatus.QUEUED,
        ),
        configuration=JobConfigurationSnapshot.from_mapping(
            "1.0",
            {"property_type": "houses"},
        ),
    )


def make_service(repository, executor):
    lifecycle = JobLifecycleService(repository=repository)

    return JobExecutionService(
        repository=repository,
        lifecycle=lifecycle,
        executor_provider=RecordingProvider(executor),
    )


def test_concurrent_execution_claim_executes_job_only_once(tmp_path):
    """Two callers must not both claim the same queued job."""

    database_path = tmp_path / "concurrent-claim.sqlite3"
    repository = ThreadLocalSQLiteRepository(database_path)

    try:
        managed_job = make_managed_job()
        repository.create(managed_job)

        executor_started = Event()
        release_executor = Event()
        executor = RecordingExecutor(
            callback=lambda job, context: (
                executor_started.set(),
                release_executor.wait(timeout=5),
            )
        )

        results = []
        errors = []

        def execute_first():
            try:
                results.append(
                    make_service(repository, executor).execute(
                        managed_job.job.id
                    )
                )
            except Exception as exc:
                errors.append(exc)

        first_thread = Thread(
            target=execute_first,
            name="first-executor",
        )
        first_thread.start()

        try:
            assert executor_started.wait(timeout=5)

            second_service = make_service(repository, executor)

            with pytest.raises(JobExecutionConflictError):
                second_service.execute(managed_job.job.id)

        finally:
            release_executor.set()
            first_thread.join(timeout=5)

        assert not first_thread.is_alive()
        assert errors == []
        assert len(executor.calls) == 1
        assert repository.get(managed_job.job.id).job.status == (
            JobStatus.COMPLETED
        )

    finally:
        repository.close()


def test_concurrent_progress_and_cancellation_preserve_both_updates(
    tmp_path,
):
    """Concurrent progress and cancellation must not overwrite each other."""

    database_path = tmp_path / "progress-cancellation.sqlite3"
    repository = ThreadLocalSQLiteRepository(database_path)

    try:
        managed_job = make_managed_job()
        repository.create(managed_job)

        # Put the job in RUNNING before the two concurrent operations.
        lifecycle = JobLifecycleService(repository=repository)
        lifecycle.transition(managed_job.job.id, JobStatus.PREPARING)
        lifecycle.transition(managed_job.job.id, JobStatus.RUNNING)

        # Both operations read the same persisted snapshot before either
        # is allowed to update it. This exposes stale read-modify-write loss.
        repository.read_barrier = Barrier(2)

        errors = []

        def report_progress():
            try:
                service_context.report_progress(
                    total_items=100,
                    processed_items=40,
                )
            except Exception as exc:
                errors.append(exc)

        def request_cancellation():
            try:
                lifecycle.request_cancellation(managed_job.job.id)
            except Exception as exc:
                errors.append(exc)

        # Use the execution service's real context implementation.
        from engine.services.job_execution import _JobExecutionContext

        service_context = _JobExecutionContext(
            job_id=managed_job.job.id,
            repository=repository,
        )

        progress_thread = Thread(
            target=report_progress,
            name="progress-writer",
        )
        cancellation_thread = Thread(
            target=request_cancellation,
            name="cancel-writer",
        )

        progress_thread.start()
        cancellation_thread.start()

        progress_thread.join(timeout=5)
        cancellation_thread.join(timeout=5)

        assert not progress_thread.is_alive()
        assert not cancellation_thread.is_alive()
        assert errors == []

        persisted = repository.get(managed_job.job.id)

        assert persisted.job.total_items == 100
        assert persisted.job.processed_items == 40
        assert persisted.job.cancellation_requested is True
        assert persisted.job.status == JobStatus.RUNNING

    finally:
        repository.close()


def test_accepted_cancellation_cannot_become_completion(tmp_path):
    """Cancellation accepted before completion commits must win."""

    database_path = tmp_path / "cancellation-completion.sqlite3"
    repository = ThreadLocalSQLiteRepository(database_path)

    try:
        managed_job = make_managed_job()
        repository.create(managed_job)

        completion_reached = Event()
        cancellation_finished = Event()

        class CoordinatedLifecycle:
            def __init__(self, delegate):
                self.delegate = delegate

            def transition(
                self,
                job_id,
                new_status,
                failure_reason=None,
            ):
                if new_status == JobStatus.COMPLETED:
                    # Pause after the execution service has checked
                    # cancellation, but before completion is persisted.
                    completion_reached.set()

                    if not cancellation_finished.wait(timeout=5):
                        raise TimeoutError(
                            "Cancellation did not finish in time"
                        )

                return self.delegate.transition(
                    job_id,
                    new_status,
                    failure_reason=failure_reason,
                )

            def request_cancellation(self, job_id):
                return self.delegate.request_cancellation(job_id)

            def acknowledge_cancellation(self, job_id):
                return self.delegate.acknowledge_cancellation(job_id)

        delegate = JobLifecycleService(repository=repository)
        lifecycle = CoordinatedLifecycle(delegate)

        executor = RecordingExecutor()
        service = JobExecutionService(
            repository=repository,
            lifecycle=lifecycle,
            executor_provider=RecordingProvider(executor),
        )

        cancellation_errors = []

        def request_cancellation():
            try:
                assert completion_reached.wait(timeout=5)
                delegate.request_cancellation(managed_job.job.id)
            except Exception as exc:
                cancellation_errors.append(exc)
            finally:
                cancellation_finished.set()

        cancellation_thread = Thread(
            target=request_cancellation,
            name="cancellation-request",
        )
        cancellation_thread.start()

        result = service.execute(managed_job.job.id)

        cancellation_thread.join(timeout=5)

        assert not cancellation_thread.is_alive()
        assert cancellation_errors == []
        assert result.job.status == JobStatus.CANCELLED

        persisted = repository.get(managed_job.job.id)
        assert persisted.job.status == JobStatus.CANCELLED
        assert persisted.job.cancellation_requested is True

    finally:
        repository.close()
