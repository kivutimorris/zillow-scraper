"""Concurrency-safety tests for managed job execution."""

from threading import Barrier, Lock, Thread, current_thread

from engine.contracts.job import Job, JobCategory, JobMode, JobStatus
from engine.contracts.job_execution import JobExecutionConflictError
from engine.contracts.job_management import (
    JobConfigurationSnapshot,
    ManagedJob,
)
from engine.services.job_execution import (
    JobExecutionService,
    _JobExecutionContext,
)
from engine.services.job_lifecycle import JobLifecycleService
from engine.services.job_repository import SQLiteJobRepository


class ThreadLocalSQLiteRepository:
    """Give each thread its own SQLite connection to a shared database."""

    def __init__(self, database_path):
        self.database_path = database_path
        self.local = __import__("threading").local()
        self.connections = []
        self.connections_lock = Lock()

        self.claim_barrier = None
        self.claim_threads = set()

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
        return self._repository().get(job_id)

    def update(self, managed_job):
        return self._repository().update(managed_job)

    def list_all(self):
        return self._repository().list_all()

    def claim_queued(self, job_id):
        # Make both execution callers contend for the atomic claim itself.
        barrier = self.claim_barrier
        if (
            barrier is not None
            and current_thread().name in self.claim_threads
        ):
            barrier.wait(timeout=5)

        return self._repository().claim_queued(job_id)

    def transition(self, job_id, new_status, failure_reason=None):
        return self._repository().transition(
            job_id,
            new_status,
            failure_reason=failure_reason,
        )

    def update_progress(
        self,
        job_id,
        *,
        total_items,
        processed_items,
    ):
        return self._repository().update_progress(
            job_id,
            total_items=total_items,
            processed_items=processed_items,
        )

    def request_cancellation(self, job_id):
        return self._repository().request_cancellation(job_id)

    def acknowledge_cancellation(self, job_id):
        return self._repository().acknowledge_cancellation(job_id)

    def close_current_thread(self):
        """Close the SQLite connection owned by the calling thread."""
        repository = getattr(self.local, "repository", None)

        if repository is not None:
            repository.close()
            self.local.repository = None

    def close(self):
        self.close_current_thread()


class RecordingExecutor:
    def __init__(self):
        self.calls = []
        self.lock = Lock()

    def execute(self, managed_job, context):
        with self.lock:
            self.calls.append(managed_job.job.id)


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
    """Two callers contending for one atomic claim cannot both execute."""

    database_path = tmp_path / "concurrent-claim.sqlite3"
    repository = ThreadLocalSQLiteRepository(database_path)

    try:
        managed_job = make_managed_job()
        repository.create(managed_job)

        # Ensure both callers reach the atomic claim before either claims.
        repository.claim_barrier = Barrier(2)
        repository.claim_threads = {"executor-a", "executor-b"}

        executor = RecordingExecutor()

        results = []
        errors = []
        result_lock = Lock()

        def execute_job():
            try:
                result = make_service(repository, executor).execute(
                    managed_job.job.id
                )

                with result_lock:
                    results.append(result)

            except Exception as exc:
                with result_lock:
                    errors.append(exc)

            finally:
                repository.close_current_thread()

        first_thread = Thread(
            target=execute_job,
            name="executor-a",
        )
        second_thread = Thread(
            target=execute_job,
            name="executor-b",
        )

        first_thread.start()
        second_thread.start()

        first_thread.join(timeout=10)
        second_thread.join(timeout=10)

        assert not first_thread.is_alive()
        assert not second_thread.is_alive()

        # Exactly one caller must execute successfully.
        assert len(results) == 1
        assert len(errors) == 1
        assert isinstance(errors[0], JobExecutionConflictError)

        # The losing caller must not execute the job.
        assert executor.calls == [managed_job.job.id]

        persisted = repository.get(managed_job.job.id)
        assert persisted.job.status == JobStatus.COMPLETED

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

        lifecycle = JobLifecycleService(repository=repository)
        lifecycle.transition(managed_job.job.id, JobStatus.PREPARING)
        lifecycle.transition(managed_job.job.id, JobStatus.RUNNING)

        errors = []
        error_lock = Lock()

        service_context = _JobExecutionContext(
            job_id=managed_job.job.id,
            repository=repository,
        )

        def report_progress():
            try:
                service_context.report_progress(
                    total_items=100,
                    processed_items=40,
                )
            except Exception as exc:
                with error_lock:
                    errors.append(exc)
            finally:
                repository.close_current_thread()

        def request_cancellation():
            try:
                lifecycle.request_cancellation(managed_job.job.id)
            except Exception as exc:
                with error_lock:
                    errors.append(exc)
            finally:
                repository.close_current_thread()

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

        progress_thread.join(timeout=10)
        cancellation_thread.join(timeout=10)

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

        completion_reached = __import__("threading").Event()
        cancellation_finished = __import__("threading").Event()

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
                    # Pause before persisting completion so cancellation
                    # can be accepted and win the competing transition.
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
                if not completion_reached.wait(timeout=5):
                    raise TimeoutError(
                        "Completion transition was not reached"
                    )

                delegate.request_cancellation(managed_job.job.id)

            except Exception as exc:
                cancellation_errors.append(exc)

            finally:
                repository.close_current_thread()
                cancellation_finished.set()

        cancellation_thread = Thread(
            target=request_cancellation,
            name="cancellation-request",
        )
        cancellation_thread.start()

        result = service.execute(managed_job.job.id)

        cancellation_thread.join(timeout=10)

        assert not cancellation_thread.is_alive()
        assert cancellation_errors == []

        assert result.job.status == JobStatus.CANCELLED

        persisted = repository.get(managed_job.job.id)

        assert persisted.job.status == JobStatus.CANCELLED
        assert persisted.job.cancellation_requested is True

    finally:
        repository.close()
