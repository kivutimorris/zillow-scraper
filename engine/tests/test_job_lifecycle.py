"""Tests for persisted job lifecycle transitions and recovery."""

import pytest

from engine.contracts.job import (
    Job,
    JobCategory,
    JobMode,
    JobStatus,
)
from engine.contracts.job_lifecycle import (
    JobLifecycle,
    JobLifecycleTransitionError,
)
from engine.contracts.job_management import (
    JobConfigurationSnapshot,
    ManagedJob,
)
from engine.services.job_lifecycle import JobLifecycleService
from engine.services.job_repository import SQLiteJobRepository


@pytest.fixture
def repository(tmp_path):
    repo = SQLiteJobRepository(tmp_path / "lifecycle.sqlite3")
    yield repo
    repo.close()


@pytest.fixture
def service(repository):
    return JobLifecycleService(repository=repository)


@pytest.fixture
def configuration():
    return JobConfigurationSnapshot.from_mapping(
        "1.0",
        {"property_type": "houses"},
    )


def make_managed_job(
    *,
    configuration,
    status=JobStatus.QUEUED,
    **job_kwargs,
):
    if status == JobStatus.CANCELLED:
        job_kwargs.setdefault("cancellation_requested", True)

    return ManagedJob(
        job=Job(
            category=JobCategory.SALE,
            mode=JobMode.LOCAL,
            status=status,
            **job_kwargs,
        ),
        configuration=configuration,
    )


def persist(repository, managed_job):
    repository.create(managed_job)
    return managed_job


def test_service_implements_lifecycle_contract(service):
    assert isinstance(service, JobLifecycle)


# ---------------------------------------------------------------------
# Valid transitions
# ---------------------------------------------------------------------


@pytest.mark.parametrize(
    ("initial_status", "new_status"),
    [
        (JobStatus.QUEUED, JobStatus.PREPARING),
        (JobStatus.PREPARING, JobStatus.RUNNING),
        (JobStatus.PREPARING, JobStatus.PAUSED),
        (JobStatus.PREPARING, JobStatus.FAILED),
        (JobStatus.PREPARING, JobStatus.CANCELLED),
        (JobStatus.RUNNING, JobStatus.PAUSED),
        (JobStatus.RUNNING, JobStatus.COMPLETED),
        (JobStatus.RUNNING, JobStatus.FAILED),
        (JobStatus.RUNNING, JobStatus.CANCELLED),
        (JobStatus.PAUSED, JobStatus.RUNNING),
        (JobStatus.PAUSED, JobStatus.FAILED),
        (JobStatus.PAUSED, JobStatus.CANCELLED),
    ],
)
def test_transition_persists_valid_status_changes(
    service,
    repository,
    configuration,
    initial_status,
    new_status,
):
    managed = make_managed_job(
        configuration=configuration,
        status=initial_status,
    )

    if new_status == JobStatus.CANCELLED:
        managed.job.request_cancellation()

    persist(repository, managed)

    updated = service.transition(managed.job.id, new_status)
    retrieved = repository.get(managed.job.id)

    assert updated.job.status == new_status
    assert retrieved.job.status == new_status


# ---------------------------------------------------------------------
# Invalid transitions
# ---------------------------------------------------------------------


@pytest.mark.parametrize(
    ("initial_status", "new_status"),
    [
        (JobStatus.QUEUED, JobStatus.RUNNING),
        (JobStatus.QUEUED, JobStatus.COMPLETED),
        (JobStatus.QUEUED, JobStatus.FAILED),
        (JobStatus.PREPARING, JobStatus.COMPLETED),
        (JobStatus.RUNNING, JobStatus.PREPARING),
        (JobStatus.PAUSED, JobStatus.COMPLETED),
        (JobStatus.COMPLETED, JobStatus.QUEUED),
        (JobStatus.FAILED, JobStatus.QUEUED),
        (JobStatus.CANCELLED, JobStatus.QUEUED),
    ],
)
def test_transition_rejects_invalid_status_changes(
    service,
    repository,
    configuration,
    initial_status,
    new_status,
):
    managed = persist(
        repository,
        make_managed_job(
            configuration=configuration,
            status=initial_status,
        ),
    )

    original_updated_at = managed.job.updated_at

    with pytest.raises(JobLifecycleTransitionError):
        service.transition(managed.job.id, new_status)

    retrieved = repository.get(managed.job.id)

    assert retrieved.job.status == initial_status
    assert retrieved.job.updated_at == original_updated_at


# ---------------------------------------------------------------------
# Failure reasons
# ---------------------------------------------------------------------


def test_transition_persists_failure_reason(
    service,
    repository,
    configuration,
):
    managed = persist(
        repository,
        make_managed_job(
            configuration=configuration,
            status=JobStatus.RUNNING,
        ),
    )

    service.transition(
        managed.job.id,
        JobStatus.FAILED,
        failure_reason="network_error",
    )

    retrieved = repository.get(managed.job.id)

    assert retrieved.job.status == JobStatus.FAILED
    assert retrieved.job.failure_reason == "network_error"
    assert retrieved.job.cancellation_requested is False


def test_transition_allows_failed_status_without_reason(
    service,
    repository,
    configuration,
):
    managed = persist(
        repository,
        make_managed_job(
            configuration=configuration,
            status=JobStatus.RUNNING,
        ),
    )

    service.transition(managed.job.id, JobStatus.FAILED)

    retrieved = repository.get(managed.job.id)

    assert retrieved.job.status == JobStatus.FAILED
    assert retrieved.job.failure_reason is None


@pytest.mark.parametrize(
    "failure_reason",
    [
        "",
        " ",
        "\t",
        "\n",
        123,
        False,
    ],
)
def test_transition_rejects_invalid_failure_reason(
    service,
    repository,
    configuration,
    failure_reason,
):
    managed = persist(
        repository,
        make_managed_job(
            configuration=configuration,
            status=JobStatus.RUNNING,
        ),
    )

    original_updated_at = managed.job.updated_at

    with pytest.raises(JobLifecycleTransitionError):
        service.transition(
            managed.job.id,
            JobStatus.FAILED,
            failure_reason=failure_reason,
        )

    retrieved = repository.get(managed.job.id)

    assert retrieved.job.status == JobStatus.RUNNING
    assert retrieved.job.failure_reason is None
    assert retrieved.job.updated_at == original_updated_at


def test_failure_reason_is_rejected_for_non_failed_transition(
    service,
    repository,
    configuration,
):
    managed = persist(
        repository,
        make_managed_job(
            configuration=configuration,
            status=JobStatus.RUNNING,
        ),
    )

    with pytest.raises(JobLifecycleTransitionError):
        service.transition(
            managed.job.id,
            JobStatus.PAUSED,
            failure_reason="not_allowed",
        )

    assert repository.get(managed.job.id).job.status == JobStatus.RUNNING


# ---------------------------------------------------------------------
# Cancellation
# ---------------------------------------------------------------------


def test_request_cancellation_persists_request_without_status_change(
    service,
    repository,
    configuration,
):
    managed = persist(
        repository,
        make_managed_job(configuration=configuration),
    )

    service.request_cancellation(managed.job.id)

    retrieved = repository.get(managed.job.id)

    assert retrieved.job.status == JobStatus.QUEUED
    assert retrieved.job.cancellation_requested is True


def test_repeated_cancellation_request_is_idempotent(
    service,
    repository,
    configuration,
):
    managed = persist(
        repository,
        make_managed_job(configuration=configuration),
    )

    service.request_cancellation(managed.job.id)
    first_updated_at = repository.get(managed.job.id).job.updated_at

    service.request_cancellation(managed.job.id)
    second_updated_at = repository.get(managed.job.id).job.updated_at

    assert second_updated_at == first_updated_at
    assert repository.get(managed.job.id).job.cancellation_requested is True


def test_acknowledge_cancellation_persists_cancelled_status(
    service,
    repository,
    configuration,
):
    managed = persist(
        repository,
        make_managed_job(
            configuration=configuration,
            status=JobStatus.RUNNING,
        ),
    )

    service.request_cancellation(managed.job.id)
    service.acknowledge_cancellation(managed.job.id)

    retrieved = repository.get(managed.job.id)

    assert retrieved.job.status == JobStatus.CANCELLED
    assert retrieved.job.cancellation_requested is True


def test_acknowledgement_without_request_is_rejected(
    service,
    repository,
    configuration,
):
    managed = persist(
        repository,
        make_managed_job(configuration=configuration),
    )

    with pytest.raises(JobLifecycleTransitionError):
        service.acknowledge_cancellation(managed.job.id)

    retrieved = repository.get(managed.job.id)

    assert retrieved.job.status == JobStatus.QUEUED
    assert retrieved.job.cancellation_requested is False


def test_cancellation_request_on_terminal_job_is_rejected(
    service,
    repository,
    configuration,
):
    managed = persist(
        repository,
        make_managed_job(
            configuration=configuration,
            status=JobStatus.COMPLETED,
        ),
    )

    with pytest.raises(JobLifecycleTransitionError):
        service.request_cancellation(managed.job.id)

    assert repository.get(managed.job.id).job.status == JobStatus.COMPLETED


# ---------------------------------------------------------------------
# Rollback after mutation failure
# ---------------------------------------------------------------------


def test_mutation_failure_restores_in_memory_job(
    service,
    repository,
    configuration,
    monkeypatch,
):
    managed = make_managed_job(configuration=configuration)
    persist(repository, managed)

    original_updated_at = managed.job.updated_at

    def fail_after_mutation(new_status, failure_reason=None):
        managed.job.status = new_status
        raise RuntimeError("simulated mutation failure")

    monkeypatch.setattr(managed.job, "transition_to", fail_after_mutation)

    original_get = repository.get
    
    monkeypatch.setattr(
        repository,
        "get",
        lambda job_id: managed,
    )

    with pytest.raises(JobLifecycleTransitionError):
        service.transition(managed.job.id, JobStatus.PREPARING)

    assert managed.job.status == JobStatus.QUEUED
    assert managed.job.updated_at == original_updated_at

    stored = original_get(managed.job.id)

    assert stored.job.status == JobStatus.QUEUED
    assert stored.job.updated_at == original_updated_at


# ---------------------------------------------------------------------
# Atomic transition failures
# ---------------------------------------------------------------------


def test_transition_validation_error_is_translated(
    service,
    repository,
    configuration,
    monkeypatch,
):
    managed = persist(
        repository,
        make_managed_job(configuration=configuration),
    )

    def fail_transition(job_id, new_status, failure_reason=None):
        raise ValueError("simulated invalid transition")

    monkeypatch.setattr(repository, "transition", fail_transition)

    with pytest.raises(
        JobLifecycleTransitionError,
        match="simulated invalid transition",
    ):
        service.transition(managed.job.id, JobStatus.PREPARING)


def test_unexpected_transition_failure_propagates_without_changing_record(
    service,
    repository,
    configuration,
    monkeypatch,
):
    managed = persist(
        repository,
        make_managed_job(configuration=configuration),
    )

    original_transition = repository.transition
    original_record = repository.get(managed.job.id)

    def fail_transition(job_id, new_status, failure_reason=None):
        raise RuntimeError("database unavailable")

    monkeypatch.setattr(repository, "transition", fail_transition)

    with pytest.raises(RuntimeError, match="database unavailable"):
        service.transition(managed.job.id, JobStatus.PREPARING)

    # Verify the stored record using the repository's normal read path.
    # The original transition is retained for completeness and to make
    # the test's atomic-operation boundary explicit.
    assert repository.get(managed.job.id).job.status == JobStatus.QUEUED
    assert (
        repository.get(managed.job.id).job.updated_at
        == original_record.job.updated_at
    )


def test_atomic_transition_persists_successful_change(
    service,
    repository,
    configuration,
):
    managed = persist(
        repository,
        make_managed_job(configuration=configuration),
    )

    updated = service.transition(
        managed.job.id,
        JobStatus.PREPARING,
    )

    stored = repository.get(managed.job.id)

    assert updated.job.status == JobStatus.PREPARING
    assert stored.job.status == JobStatus.PREPARING

# ---------------------------------------------------------------------
# Interrupted-job recovery
# ---------------------------------------------------------------------


@pytest.mark.parametrize(
    "interrupted_status",
    [
        JobStatus.PREPARING,
        JobStatus.RUNNING,
        JobStatus.PAUSED,
    ],
)
def test_recovery_marks_interrupted_jobs_failed(
    service,
    repository,
    configuration,
    interrupted_status,
):
    managed = persist(
        repository,
        make_managed_job(
            configuration=configuration,
            status=interrupted_status,
        ),
    )

    recovered = service.recover_interrupted_jobs()
    retrieved = repository.get(managed.job.id)

    assert len(recovered) == 1
    assert recovered[0].job.id == managed.job.id
    assert retrieved.job.status == JobStatus.FAILED
    assert retrieved.job.failure_reason == "interrupted_by_restart"
    assert retrieved.job.cancellation_requested is False


def test_recovery_preserves_queued_jobs(
    service,
    repository,
    configuration,
):
    managed = persist(
        repository,
        make_managed_job(configuration=configuration),
    )

    original_updated_at = managed.job.updated_at

    recovered = service.recover_interrupted_jobs()
    retrieved = repository.get(managed.job.id)

    assert recovered == ()
    assert retrieved.job.status == JobStatus.QUEUED
    assert retrieved.job.updated_at == original_updated_at


@pytest.mark.parametrize(
    "terminal_status",
    [
        JobStatus.COMPLETED,
        JobStatus.FAILED,
        JobStatus.CANCELLED,
    ],
)
def test_recovery_preserves_terminal_jobs(
    service,
    repository,
    configuration,
    terminal_status,
):
    managed = persist(
        repository,
        make_managed_job(
            configuration=configuration,
            status=terminal_status,
            failure_reason=(
                "existing_failure"
                if terminal_status == JobStatus.FAILED
                else None
            ),
        ),
    )

    original_updated_at = managed.job.updated_at
    original_failure_reason = managed.job.failure_reason
    original_cancellation = managed.job.cancellation_requested

    recovered = service.recover_interrupted_jobs()
    retrieved = repository.get(managed.job.id)

    assert recovered == ()
    assert retrieved.job.status == terminal_status
    assert retrieved.job.updated_at == original_updated_at
    assert retrieved.job.failure_reason == original_failure_reason
    assert retrieved.job.cancellation_requested == original_cancellation


def test_recovery_handles_multiple_interrupted_jobs_in_repository_order(
    service,
    repository,
    configuration,
):
    jobs = [
        make_managed_job(
            configuration=configuration,
            status=JobStatus.PREPARING,
        ),
        make_managed_job(
            configuration=configuration,
            status=JobStatus.RUNNING,
        ),
        make_managed_job(
            configuration=configuration,
            status=JobStatus.PAUSED,
        ),
    ]

    for managed in jobs:
        persist(repository, managed)

    recovered = service.recover_interrupted_jobs()

    assert tuple(item.job.id for item in recovered) == tuple(
        item.job.id for item in jobs
    )
    assert all(
        repository.get(item.job.id).job.status == JobStatus.FAILED
        for item in jobs
    )


def test_recovery_is_idempotent(
    service,
    repository,
    configuration,
):
    managed = persist(
        repository,
        make_managed_job(
            configuration=configuration,
            status=JobStatus.RUNNING,
        ),
    )

    first_recovery = service.recover_interrupted_jobs()
    first_updated_at = repository.get(managed.job.id).job.updated_at

    second_recovery = service.recover_interrupted_jobs()
    second_updated_at = repository.get(managed.job.id).job.updated_at

    assert len(first_recovery) == 1
    assert second_recovery == ()
    assert second_updated_at == first_updated_at


def test_recovery_returns_empty_tuple_for_empty_repository(service):
    assert service.recover_interrupted_jobs() == ()


def test_recovery_does_not_modify_queued_or_terminal_jobs(
    service,
    repository,
    configuration,
):
    jobs = [
        make_managed_job(
            configuration=configuration,
            status=JobStatus.QUEUED,
        ),
        make_managed_job(
            configuration=configuration,
            status=JobStatus.COMPLETED,
        ),
        make_managed_job(
            configuration=configuration,
            status=JobStatus.FAILED,
        ),
        make_managed_job(
            configuration=configuration,
            status=JobStatus.CANCELLED,
        ),
    ]

    for managed in jobs:
        persist(repository, managed)

    original_timestamps = {
        item.job.id: item.job.updated_at
        for item in jobs
    }

    assert service.recover_interrupted_jobs() == ()

    for item in jobs:
        retrieved = repository.get(item.job.id)
        assert retrieved.job.updated_at == original_timestamps[item.job.id]
