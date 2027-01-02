"""Service-level tests for managed job execution orchestration."""

from datetime import datetime, timedelta, timezone

import pytest

from engine.contracts.job import (
    Job,
    JobCategory,
    JobMode,
    JobStatus,
)
from engine.contracts.job_execution import (
    InvalidJobExecutionDependencyError,
    JobExecution,
    JobExecutionConflictError,
    JobExecutorError,
)
from engine.contracts.job_management import (
    JobConfigurationSnapshot,
    ManagedJob,
)
from engine.services.job_execution import JobExecutionService
from engine.services.job_lifecycle import JobLifecycleService
from engine.services.job_repository import SQLiteJobRepository


@pytest.fixture
def repository(tmp_path):
    repo = SQLiteJobRepository(tmp_path / "execution.sqlite3")
    yield repo
    repo.close()


@pytest.fixture
def lifecycle(repository):
    return JobLifecycleService(repository=repository)


@pytest.fixture
def configuration():
    return JobConfigurationSnapshot.from_mapping(
        "1.0",
        {"property_type": "houses"},
    )


class RecordingExecutor:
    """Executor that records calls and optionally runs a callback."""

    def __init__(self, callback=None):
        self.callback = callback
        self.calls = []

    def execute(self, managed_job, context):
        self.calls.append((managed_job, context))

        if self.callback is not None:
            self.callback(managed_job, context)


class RecordingExecutorProvider:
    """Provider that records executor resolution requests."""

    def __init__(self, executor):
        self.executor = executor
        self.requests = []

    def get_executor(self, *, category, mode):
        self.requests.append((category, mode))
        return self.executor


@pytest.fixture
def executor():
    return RecordingExecutor()


@pytest.fixture
def provider(executor):
    return RecordingExecutorProvider(executor)


@pytest.fixture
def service(repository, lifecycle, provider):
    return JobExecutionService(
        repository=repository,
        lifecycle=lifecycle,
        executor_provider=provider,
    )


def make_managed_job(
    configuration,
    *,
    category=JobCategory.SALE,
    mode=JobMode.LOCAL,
    status=JobStatus.QUEUED,
    created_at=None,
):
    job_kwargs = {
        "category": category,
        "mode": mode,
        "status": status,
    }

    if created_at is not None:
        job_kwargs["created_at"] = created_at

    return ManagedJob(
        job=Job(**job_kwargs),
        configuration=configuration,
    )


def persist(repository, managed_job):
    repository.create(managed_job)
    return managed_job


# ---------------------------------------------------------------------
# Service construction and contract
# ---------------------------------------------------------------------


def test_service_implements_execution_contract(service):
    assert isinstance(service, JobExecution)


def test_constructor_rejects_invalid_repository(
    lifecycle,
    provider,
):
    with pytest.raises(InvalidJobExecutionDependencyError):
        JobExecutionService(
            repository=object(),
            lifecycle=lifecycle,
            executor_provider=provider,
        )


def test_constructor_rejects_invalid_lifecycle(
    repository,
    provider,
):
    with pytest.raises(InvalidJobExecutionDependencyError):
        JobExecutionService(
            repository=repository,
            lifecycle=object(),
            executor_provider=provider,
        )


def test_constructor_rejects_invalid_executor_provider(
    repository,
    lifecycle,
):
    with pytest.raises(InvalidJobExecutionDependencyError):
        JobExecutionService(
            repository=repository,
            lifecycle=lifecycle,
            executor_provider=object(),
        )


# ---------------------------------------------------------------------
# Individual job execution
# ---------------------------------------------------------------------


def test_execute_transitions_job_to_completed(
    service,
    repository,
    configuration,
):
    managed = persist(
        repository,
        make_managed_job(configuration),
    )

    result = service.execute(managed.job.id)

    persisted = repository.get(managed.job.id)

    assert result.job.status == JobStatus.COMPLETED
    assert persisted.job.status == JobStatus.COMPLETED


def test_execute_transitions_through_preparing_and_running(
    repository,
    lifecycle,
    provider,
    configuration,
):
    observed_statuses = []

    class RecordingLifecycle:
        def __init__(self, delegate):
            self.delegate = delegate

        def transition(
            self,
            job_id,
            new_status,
            failure_reason=None,
        ):
            observed_statuses.append(new_status)
            return self.delegate.transition(
                job_id,
                new_status,
                failure_reason=failure_reason,
            )

        def request_cancellation(self, job_id):
            return self.delegate.request_cancellation(job_id)

        def acknowledge_cancellation(self, job_id):
            return self.delegate.acknowledge_cancellation(job_id)

    recording_lifecycle = RecordingLifecycle(lifecycle)

    def record_status(managed_job, context):
        assert repository.get(managed_job.job.id).job.status == (
            JobStatus.RUNNING
        )

    provider.executor = RecordingExecutor(callback=record_status)

    managed = persist(
        repository,
        make_managed_job(configuration),
    )

    service = JobExecutionService(
        repository=repository,
        lifecycle=recording_lifecycle,
        executor_provider=provider,
    )

    service.execute(managed.job.id)

    assert observed_statuses == [
        JobStatus.RUNNING,
        JobStatus.COMPLETED,
    ]
    assert repository.get(managed.job.id).job.status == JobStatus.COMPLETED


def test_running_transition_failure_marks_preparing_job_failed(
    repository,
    lifecycle,
    provider,
    configuration,
):
    class FailingRunningLifecycle:
        def __init__(self, delegate):
            self.delegate = delegate
            self.running_transition_attempts = 0

        def transition(
            self,
            job_id,
            new_status,
            failure_reason=None,
        ):
            if new_status == JobStatus.RUNNING:
                self.running_transition_attempts += 1
                raise RuntimeError("simulated running transition failure")

            return self.delegate.transition(
                job_id,
                new_status,
                failure_reason=failure_reason,
            )

        def request_cancellation(self, job_id):
            return self.delegate.request_cancellation(job_id)

        def acknowledge_cancellation(self, job_id):
            return self.delegate.acknowledge_cancellation(job_id)

    recording_lifecycle = FailingRunningLifecycle(lifecycle)

    managed = persist(
        repository,
        make_managed_job(configuration),
    )

    service = JobExecutionService(
        repository=repository,
        lifecycle=recording_lifecycle,
        executor_provider=provider,
    )

    with pytest.raises(JobExecutorError):
        service.execute(managed.job.id)

    persisted = repository.get(managed.job.id)

    assert recording_lifecycle.running_transition_attempts == 1
    assert persisted.job.status == JobStatus.FAILED
    assert persisted.job.failure_reason == (
        "simulated running transition failure"
    )
    assert provider.executor.calls == []


def test_execute_resolves_executor_using_job_category_and_mode(
    service,
    repository,
    provider,
    configuration,
):
    managed = persist(
        repository,
        make_managed_job(
            configuration,
            category=JobCategory.RENT,
            mode=JobMode.CLOUD,
        ),
    )

    service.execute(managed.job.id)

    assert provider.requests == [
        (JobCategory.RENT, JobMode.CLOUD),
    ]


def test_executor_receives_persisted_managed_job_and_context(
    service,
    repository,
    executor,
    configuration,
):
    managed = persist(
        repository,
        make_managed_job(configuration),
    )

    service.execute(managed.job.id)

    assert len(executor.calls) == 1

    received_job, received_context = executor.calls[0]

    assert received_job.job.id == managed.job.id
    assert received_job.configuration == configuration
    assert received_job.job.status == JobStatus.RUNNING
    assert received_context.cancellation_requested is False


def test_execute_rejects_job_that_is_not_queued(
    service,
    repository,
    configuration,
):
    managed = persist(
        repository,
        make_managed_job(
            configuration,
            status=JobStatus.RUNNING,
        ),
    )

    with pytest.raises(JobExecutionConflictError):
        service.execute(managed.job.id)

    assert repository.get(managed.job.id).job.status == JobStatus.RUNNING


def test_execute_does_not_call_executor_for_unclaimable_job(
    service,
    repository,
    executor,
    configuration,
):
    managed = persist(
        repository,
        make_managed_job(
            configuration,
            status=JobStatus.COMPLETED,
        ),
    )

    with pytest.raises(JobExecutionConflictError):
        service.execute(managed.job.id)

    assert executor.calls == []


# ---------------------------------------------------------------------
# Progress persistence
# ---------------------------------------------------------------------


def test_progress_report_persists_total_and_processed_items(
    service,
    repository,
    provider,
    configuration,
):
    def report_progress(managed_job, context):
        context.report_progress(
            total_items=100,
            processed_items=25,
        )

    provider.executor = RecordingExecutor(callback=report_progress)

    managed = persist(
        repository,
        make_managed_job(configuration),
    )

    service.execute(managed.job.id)

    persisted = repository.get(managed.job.id)

    assert persisted.job.total_items == 100
    assert persisted.job.processed_items == 25
    assert persisted.job.progress == 25.0
    assert persisted.job.status == JobStatus.COMPLETED


def test_multiple_progress_reports_persist_latest_progress(
    service,
    repository,
    provider,
    configuration,
):
    def report_progress(managed_job, context):
        context.report_progress(
            total_items=100,
            processed_items=10,
        )
        context.report_progress(
            total_items=100,
            processed_items=60,
        )

    provider.executor = RecordingExecutor(
        callback=report_progress,
    )

    managed = persist(
        repository,
        make_managed_job(configuration),
    )

    service.execute(managed.job.id)

    persisted = repository.get(managed.job.id)

    assert persisted.job.total_items == 100
    assert persisted.job.processed_items == 60
    assert persisted.job.progress == 60.0


# ---------------------------------------------------------------------
# Cancellation
# ---------------------------------------------------------------------


def test_execution_context_exposes_live_cancellation_request(
    repository,
    lifecycle,
    configuration,
):
    observed_cancellation = []

    def request_cancellation(managed_job, context):
        lifecycle.request_cancellation(managed_job.job.id)
        observed_cancellation.append(context.cancellation_requested)

    executor = RecordingExecutor(callback=request_cancellation)
    provider = RecordingExecutorProvider(executor)

    service = JobExecutionService(
        repository=repository,
        lifecycle=lifecycle,
        executor_provider=provider,
    )

    managed = persist(
        repository,
        make_managed_job(configuration),
    )

    service.execute(managed.job.id)

    assert observed_cancellation == [True]


def test_execution_acknowledges_cancellation_after_executor_returns(
    repository,
    lifecycle,
    configuration,
):
    def request_cancellation(managed_job, context):
        lifecycle.request_cancellation(managed_job.job.id)

    executor = RecordingExecutor(callback=request_cancellation)
    provider = RecordingExecutorProvider(executor)

    service = JobExecutionService(
        repository=repository,
        lifecycle=lifecycle,
        executor_provider=provider,
    )

    managed = persist(
        repository,
        make_managed_job(configuration),
    )

    result = service.execute(managed.job.id)
    persisted = repository.get(managed.job.id)

    assert result.job.status == JobStatus.CANCELLED
    assert persisted.job.status == JobStatus.CANCELLED
    assert persisted.job.cancellation_requested is True


def test_execution_without_cancellation_completes_normally(
    service,
    repository,
    configuration,
):
    managed = persist(
        repository,
        make_managed_job(configuration),
    )

    result = service.execute(managed.job.id)

    assert result.job.status == JobStatus.COMPLETED
    assert result.job.cancellation_requested is False


# ---------------------------------------------------------------------
# Executor failure handling
# ---------------------------------------------------------------------


def test_executor_failure_marks_job_failed(
    service,
    repository,
    provider,
    configuration,
):
    def fail_execution(managed_job, context):
        raise RuntimeError("simulated executor failure")

    provider.executor = RecordingExecutor(
        callback=fail_execution,
    )

    managed = persist(
        repository,
        make_managed_job(configuration),
    )

    with pytest.raises(JobExecutorError):
        service.execute(managed.job.id)

    persisted = repository.get(managed.job.id)

    assert persisted.job.status == JobStatus.FAILED
    assert persisted.job.failure_reason


def test_executor_failure_preserves_original_exception_as_cause(
    service,
    repository,
    provider,
    configuration,
):
    original_error = RuntimeError("simulated executor failure")

    def fail_execution(managed_job, context):
        raise original_error

    provider.executor = RecordingExecutor(
        callback=fail_execution,
    )

    managed = persist(
        repository,
        make_managed_job(configuration),
    )

    with pytest.raises(JobExecutorError) as exc_info:
        service.execute(managed.job.id)

    assert exc_info.value.__cause__ is original_error


def test_executor_failure_preserves_reported_progress(
    service,
    repository,
    provider,
    configuration,
):
    def report_then_fail(managed_job, context):
        context.report_progress(
            total_items=50,
            processed_items=20,
        )
        raise RuntimeError("executor stopped")

    provider.executor = RecordingExecutor(
        callback=report_then_fail,
    )

    managed = persist(
        repository,
        make_managed_job(configuration),
    )

    with pytest.raises(JobExecutorError):
        service.execute(managed.job.id)

    persisted = repository.get(managed.job.id)

    assert persisted.job.status == JobStatus.FAILED
    assert persisted.job.total_items == 50
    assert persisted.job.processed_items == 20


# ---------------------------------------------------------------------
# FIFO execution
# ---------------------------------------------------------------------


def test_execute_next_returns_none_when_repository_is_empty(service):
    assert service.execute_next() is None


def test_execute_next_executes_oldest_queued_job(
    repository,
    lifecycle,
    configuration,
):
    execution_order = []

    def record_execution(managed_job, context):
        execution_order.append(managed_job.job.id)

    executor = RecordingExecutor(callback=record_execution)
    provider = RecordingExecutorProvider(executor)

    service = JobExecutionService(
        repository=repository,
        lifecycle=lifecycle,
        executor_provider=provider,
    )

    base_time = datetime(2027, 1, 1, tzinfo=timezone.utc)

    first = persist(
        repository,
        make_managed_job(
            configuration,
            category=JobCategory.SALE,
            created_at=base_time,
        ),
    )
    second = persist(
        repository,
        make_managed_job(
            configuration,
            category=JobCategory.RENT,
            created_at=base_time + timedelta(seconds=1),
        ),
    )
    third = persist(
        repository,
        make_managed_job(
            configuration,
            category=JobCategory.SOLD,
            created_at=base_time + timedelta(seconds=2),
        ),
    )

    result = service.execute_next()

    assert result.job.id == first.job.id
    assert execution_order == [first.job.id]

    assert repository.get(second.job.id).job.status == JobStatus.QUEUED
    assert repository.get(third.job.id).job.status == JobStatus.QUEUED


def test_execute_next_skips_jobs_that_are_not_queued(
    repository,
    lifecycle,
    configuration,
):
    executor = RecordingExecutor()
    provider = RecordingExecutorProvider(executor)

    service = JobExecutionService(
        repository=repository,
        lifecycle=lifecycle,
        executor_provider=provider,
    )

    completed = persist(
        repository,
        make_managed_job(
            configuration,
            status=JobStatus.COMPLETED,
        ),
    )

    queued = persist(
        repository,
        make_managed_job(
            configuration,
            category=JobCategory.RENT,
        ),
    )

    result = service.execute_next()

    assert result.job.id == queued.job.id
    assert repository.get(completed.job.id).job.status == JobStatus.COMPLETED
    assert repository.get(queued.job.id).job.status == JobStatus.COMPLETED


def test_execute_next_processes_queued_jobs_in_fifo_order(
    repository,
    lifecycle,
    configuration,
):
    execution_order = []

    executor = RecordingExecutor(
        callback=lambda managed_job, context: execution_order.append(
            managed_job.job.id
        ),
    )
    provider = RecordingExecutorProvider(executor)

    service = JobExecutionService(
        repository=repository,
        lifecycle=lifecycle,
        executor_provider=provider,
    )

    base_time = datetime(2027, 1, 1, tzinfo=timezone.utc)

    jobs = [
        persist(
            repository,
            make_managed_job(
                configuration,
                category=category,
                created_at=base_time + timedelta(seconds=index),
            ),
        )
        for index, category in enumerate(
            (
                JobCategory.SALE,
                JobCategory.RENT,
                JobCategory.SOLD,
            )
        )
    ]

    results = [
        service.execute_next(),
        service.execute_next(),
        service.execute_next(),
        service.execute_next(),
    ]

    assert tuple(item.job.id for item in results[:3]) == tuple(
        item.job.id for item in jobs
    )
    assert results[3] is None
    assert execution_order == [
        item.job.id for item in jobs
    ]


def test_executor_exception_after_cancellation_marks_job_cancelled(
    repository,
    lifecycle,
    configuration,
):
    def cancel_then_fail(managed_job, context):
        lifecycle.request_cancellation(managed_job.job.id)
        assert context.cancellation_requested is True
        raise RuntimeError("executor stopped after cancellation")

    executor = RecordingExecutor(callback=cancel_then_fail)
    provider = RecordingExecutorProvider(executor)

    service = JobExecutionService(
        repository=repository,
        lifecycle=lifecycle,
        executor_provider=provider,
    )

    managed = persist(
        repository,
        make_managed_job(configuration),
    )

    result = service.execute(managed.job.id)
    persisted = repository.get(managed.job.id)

    assert result.job.status == JobStatus.CANCELLED
    assert persisted.job.status == JobStatus.CANCELLED
    assert persisted.job.cancellation_requested is True
    assert persisted.job.failure_reason is None
