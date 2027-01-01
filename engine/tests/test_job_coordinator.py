"""Tests for the job coordinator service."""

import pytest

from engine.contracts.job import (
    JobCategory,
    JobMode,
    JobStatus,
)
from engine.contracts.job_coordinator import (
    InvalidJobCoordinatorDependencyError,
    JobCoordinatorRollbackError,
)
from engine.contracts.job_management import JobConfigurationSnapshot
from engine.contracts.job_queue import (
    DuplicateJobIdError,
    InvalidQueuePositionError,
    JobNotFoundError,
    JobNotQueuedError,
)
from engine.contracts.job_repository import JobPersistenceError
from engine.services.job_coordinator import JobCoordinatorService
from engine.services.job_queue import JobQueueService
from engine.services.job_repository import SQLiteJobRepository


@pytest.fixture
def repository(tmp_path):
    repo = SQLiteJobRepository(tmp_path / "jobs.sqlite3")
    yield repo
    repo.close()


@pytest.fixture
def queue():
    return JobQueueService()


@pytest.fixture
def configuration():
    return JobConfigurationSnapshot.from_mapping(
        "1.0",
        {"property_type": "houses", "min_price": 100000},
    )


@pytest.fixture
def coordinator(repository, queue):
    return JobCoordinatorService(
        repository=repository,
        queue=queue,
    )


def create_job(coordinator, configuration, category=JobCategory.SALE):
    return coordinator.create_and_enqueue(
        category=category,
        mode=JobMode.LOCAL,
        configuration=configuration,
    )


def test_constructor_requires_repository_contract():
    with pytest.raises(InvalidJobCoordinatorDependencyError):
        JobCoordinatorService(repository=object())


def test_constructor_accepts_default_queue_and_management(repository):
    coordinator = JobCoordinatorService(repository=repository)

    assert isinstance(coordinator.queue, JobQueueService)
    assert coordinator.queue.list_jobs() == ()


def test_create_and_enqueue_persists_initial_job(
    coordinator,
    repository,
    queue,
    configuration,
):
    managed = create_job(coordinator, configuration)

    assert managed.job.status == JobStatus.QUEUED
    assert queue.list_jobs() == (managed,)

    persisted = repository.get(managed.job.id)
    assert persisted.job.id == managed.job.id
    assert persisted.job.status == JobStatus.QUEUED
    assert persisted.configuration == configuration


@pytest.mark.parametrize("category", list(JobCategory))
def test_create_and_enqueue_supports_each_category(
    coordinator,
    configuration,
    category,
):
    managed = create_job(coordinator, configuration, category)

    assert managed.job.category == category


def test_create_and_enqueue_supports_cloud_mode(
    coordinator,
    repository,
    configuration,
):
    managed = coordinator.create_and_enqueue(
        category=JobCategory.RENT,
        mode=JobMode.CLOUD,
        configuration=configuration,
    )

    assert managed.job.mode == JobMode.CLOUD
    assert repository.get(managed.job.id).job.mode == JobMode.CLOUD


def test_create_rolls_back_queue_when_persistence_fails(
    coordinator,
    repository,
    queue,
    configuration,
    monkeypatch,
):
    def fail_create(_managed_job):
        raise JobPersistenceError("simulated database failure")

    monkeypatch.setattr(repository, "create", fail_create)

    with pytest.raises(JobPersistenceError, match="simulated"):
        create_job(coordinator, configuration)

    assert queue.list_jobs() == ()
    assert repository.list_all() == ()


def test_create_reports_rollback_failure(
    coordinator,
    repository,
    queue,
    configuration,
    monkeypatch,
):
    def fail_create(_managed_job):
        raise JobPersistenceError("database failure")

    def fail_remove(_job_id):
        raise RuntimeError("queue rollback failure")

    monkeypatch.setattr(repository, "create", fail_create)
    monkeypatch.setattr(queue, "remove", fail_remove)

    with pytest.raises(JobCoordinatorRollbackError):
        create_job(coordinator, configuration)


def test_enqueue_persisted_adds_existing_queued_job(
    coordinator,
    repository,
    queue,
    configuration,
):
    managed = create_job(coordinator, configuration)
    queue.remove(managed.job.id)

    enqueued = coordinator.enqueue_persisted(managed.job.id)

    assert enqueued.job.id == managed.job.id
    assert queue.list_jobs() == (enqueued,)
    assert repository.get(managed.job.id).job.status == JobStatus.QUEUED


def test_enqueue_persisted_rejects_non_queued_record(
    coordinator,
    repository,
    queue,
    configuration,
):
    managed = create_job(coordinator, configuration)
    persisted = repository.get(managed.job.id)
    persisted.job.request_cancellation()
    persisted.job.acknowledge_cancellation()
    repository.update(persisted)
    queue.remove(managed.job.id)

    with pytest.raises(JobNotQueuedError):
        coordinator.enqueue_persisted(managed.job.id)

    assert queue.list_jobs() == ()


def test_enqueue_persisted_rejects_duplicate_queue_entry(
    coordinator,
    configuration,
):
    managed = create_job(coordinator, configuration)

    with pytest.raises(DuplicateJobIdError):
        coordinator.enqueue_persisted(managed.job.id)


def test_enqueue_persisted_propagates_missing_record(
    coordinator,
):
    from uuid import uuid4
    from engine.contracts.job_repository import PersistedJobNotFoundError

    with pytest.raises(PersistedJobNotFoundError):
        coordinator.enqueue_persisted(uuid4())


def test_remove_queued_job_cancels_and_preserves_record(
    coordinator,
    repository,
    queue,
    configuration,
):
    managed = create_job(coordinator, configuration)

    removed = coordinator.remove_queued_job(managed.job.id)

    assert removed.job.status == JobStatus.CANCELLED
    assert removed.job.cancellation_requested is True
    assert queue.list_jobs() == ()

    persisted = repository.get(managed.job.id)
    assert persisted.job.status == JobStatus.CANCELLED
    assert persisted.job.cancellation_requested is True


def test_remove_queued_job_preserves_other_queue_order(
    coordinator,
    queue,
    configuration,
):
    first = create_job(coordinator, configuration, JobCategory.SALE)
    second = create_job(coordinator, configuration, JobCategory.RENT)
    third = create_job(coordinator, configuration, JobCategory.SOLD)

    coordinator.remove_queued_job(second.job.id)

    assert queue.list_jobs() == (first, third)


def test_remove_rejects_job_not_in_queue(coordinator):
    from uuid import uuid4

    with pytest.raises(JobNotFoundError):
        coordinator.remove_queued_job(uuid4())


def test_remove_rejects_persisted_job_that_is_not_queued(
    coordinator,
    repository,
    queue,
    configuration,
):
    managed = create_job(coordinator, configuration)
    persisted = repository.get(managed.job.id)
    persisted.job.request_cancellation()
    persisted.job.acknowledge_cancellation()
    repository.update(persisted)

    with pytest.raises(JobNotQueuedError):
        coordinator.remove_queued_job(managed.job.id)

    assert queue.list_jobs() == (managed,)


def test_remove_restores_queue_position_when_persistence_fails(
    coordinator,
    repository,
    queue,
    configuration,
):
    first = create_job(coordinator, configuration, JobCategory.SALE)
    second = create_job(coordinator, configuration, JobCategory.RENT)
    third = create_job(coordinator, configuration, JobCategory.SOLD)

    repository._connection.execute(
        """
        CREATE TRIGGER reject_job_update
        BEFORE UPDATE ON jobs
        BEGIN
            SELECT RAISE(ABORT, 'update rejected');
        END;
        """
    )
    repository._connection.commit()

    with pytest.raises(JobPersistenceError):
        coordinator.remove_queued_job(second.job.id)

    assert queue.list_jobs() == (first, second, third)
    assert repository.get(second.job.id).job.status == JobStatus.QUEUED


def test_remove_reports_queue_restore_failure(
    coordinator,
    repository,
    queue,
    configuration,
    monkeypatch,
):
    managed = create_job(coordinator, configuration)

    repository._connection.execute(
        """
        CREATE TRIGGER reject_job_update
        BEFORE UPDATE ON jobs
        BEGIN
            SELECT RAISE(ABORT, 'update rejected');
        END;
        """
    )
    repository._connection.commit()

    def fail_enqueue(_managed_job):
        raise RuntimeError("restore failed")

    monkeypatch.setattr(queue, "enqueue", fail_enqueue)

    with pytest.raises(JobCoordinatorRollbackError):
        coordinator.remove_queued_job(managed.job.id)


def test_reorder_delegates_to_queue(
    coordinator,
    queue,
    configuration,
):
    first = create_job(coordinator, configuration, JobCategory.SALE)
    second = create_job(coordinator, configuration, JobCategory.RENT)
    third = create_job(coordinator, configuration, JobCategory.SOLD)

    coordinator.reorder_queued_job(third.job.id, 0)

    assert queue.list_jobs() == (third, first, second)


def test_reorder_rejects_invalid_position(
    coordinator,
    configuration,
):
    managed = create_job(coordinator, configuration)

    with pytest.raises(InvalidQueuePositionError):
        coordinator.reorder_queued_job(managed.job.id, 1)


def test_restore_queued_jobs_restores_only_queued_records(
    repository,
    configuration,
):
    queued = []
    for category in JobCategory:
        coordinator = JobCoordinatorService(repository=repository)
        queued.append(
            coordinator.create_and_enqueue(
                category=category,
                mode=JobMode.LOCAL,
                configuration=configuration,
            )
        )

    # Mark one persisted job terminal, as if it had completed previously.
    completed = repository.get(queued[1].job.id)
    completed.job.transition_to(JobStatus.PREPARING)
    completed.job.transition_to(JobStatus.RUNNING)
    completed.job.transition_to(JobStatus.COMPLETED)
    repository.update(completed)

    restored_queue = JobQueueService()
    restored_coordinator = JobCoordinatorService(
        repository=repository,
        queue=restored_queue,
    )

    restored = restored_coordinator.restore_queued_jobs()

    assert {item.job.id for item in restored} == {
        queued[0].job.id,
        queued[2].job.id,
    }
    assert {item.job.id for item in restored_queue.list_jobs()} == {
        queued[0].job.id,
        queued[2].job.id,
    }


def test_restore_is_idempotent(
    coordinator,
    queue,
    configuration,
):
    first = create_job(coordinator, configuration, JobCategory.SALE)
    second = create_job(coordinator, configuration, JobCategory.RENT)

    restored = coordinator.restore_queued_jobs()

    assert restored == ()
    assert queue.list_jobs() == (first, second)


def test_restore_skips_ids_already_in_queue(
    repository,
    queue,
    configuration,
):
    coordinator = JobCoordinatorService(
        repository=repository,
        queue=queue,
    )
    first = create_job(coordinator, configuration)

    restored = coordinator.restore_queued_jobs()

    assert restored == ()
    assert queue.list_jobs() == (first,)


def test_restore_rolls_back_partial_enqueue_on_failure(
    repository,
    configuration,
    monkeypatch,
):
    seed_queue = JobQueueService()
    seed_coordinator = JobCoordinatorService(
        repository=repository,
        queue=seed_queue,
    )
    create_job(seed_coordinator, configuration, JobCategory.SALE)
    create_job(seed_coordinator, configuration, JobCategory.RENT)

    target_queue = JobQueueService()
    original_enqueue = target_queue.enqueue
    calls = 0

    def fail_on_second_enqueue(managed_job):
        nonlocal calls
        calls += 1
        if calls == 2:
            raise RuntimeError("simulated enqueue failure")
        original_enqueue(managed_job)

    monkeypatch.setattr(target_queue, "enqueue", fail_on_second_enqueue)
    coordinator = JobCoordinatorService(
        repository=repository,
        queue=target_queue,
    )

    with pytest.raises(RuntimeError, match="simulated"):
        coordinator.restore_queued_jobs()

    assert target_queue.list_jobs() == ()


def test_restore_reports_rollback_failure(
    repository,
    configuration,
    monkeypatch,
):
    seed_queue = JobQueueService()
    seed_coordinator = JobCoordinatorService(
        repository=repository,
        queue=seed_queue,
    )
    create_job(seed_coordinator, configuration, JobCategory.SALE)
    create_job(seed_coordinator, configuration, JobCategory.RENT)

    target_queue = JobQueueService()
    original_enqueue = target_queue.enqueue
    original_remove = target_queue.remove
    calls = 0

    def fail_on_second_enqueue(managed_job):
        nonlocal calls
        calls += 1
        if calls == 2:
            raise RuntimeError("enqueue failure")
        original_enqueue(managed_job)

    def fail_remove(_job_id):
        raise RuntimeError("rollback failure")

    monkeypatch.setattr(target_queue, "enqueue", fail_on_second_enqueue)
    monkeypatch.setattr(target_queue, "remove", fail_remove)

    coordinator = JobCoordinatorService(
        repository=repository,
        queue=target_queue,
    )

    with pytest.raises(JobCoordinatorRollbackError):
        coordinator.restore_queued_jobs()

    assert len(target_queue.list_jobs()) == 1
