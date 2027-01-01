"""Tests for the in-memory job queue service."""

from datetime import datetime, timezone
from uuid import UUID, uuid4

import pytest

from engine.contracts.job import (
    Job,
    JobCategory,
    JobMode,
    JobStatus,
)
from engine.contracts.job_management import (
    JobConfigurationSnapshot,
    ManagedJob,
)
from engine.contracts.job_queue import (
    DuplicateJobIdError,
    InvalidManagedJobError,
    InvalidQueuePositionError,
    JobNotFoundError,
    JobNotQueuedError,
)
from engine.services.job_queue import JobQueueService


@pytest.fixture
def configuration():
    return JobConfigurationSnapshot.from_mapping(
        "1.0",
        {"property_type": "any"},
    )


def make_managed_job(
    configuration,
    *,
    job_id=None,
    status=JobStatus.QUEUED,
):
    job = Job(
        id=job_id or uuid4(),
        category=JobCategory.SALE,
        mode=JobMode.LOCAL,
        status=status,
        cancellation_requested=(status == JobStatus.CANCELLED),
    )
    return ManagedJob(job=job, configuration=configuration)


@pytest.fixture
def queue():
    return JobQueueService()


def test_enqueue_accepts_queued_job(queue, configuration):
    managed = make_managed_job(configuration)

    queue.enqueue(managed)

    assert queue.list_jobs() == (managed,)


def test_enqueue_preserves_fifo_order(queue, configuration):
    jobs = [
        make_managed_job(configuration)
        for _ in range(3)
    ]

    for managed in jobs:
        queue.enqueue(managed)

    assert queue.list_jobs() == tuple(jobs)


@pytest.mark.parametrize(
    "status",
    [
        JobStatus.PREPARING,
        JobStatus.RUNNING,
        JobStatus.PAUSED,
        JobStatus.COMPLETED,
        JobStatus.FAILED,
        JobStatus.CANCELLED,
    ],
)
def test_enqueue_rejects_non_queued_jobs(
    queue,
    configuration,
    status,
):
    managed = make_managed_job(
        configuration,
        status=status,
    )

    with pytest.raises(JobNotQueuedError):
        queue.enqueue(managed)

    assert queue.list_jobs() == ()


def test_enqueue_rejects_non_managed_job(queue):
    with pytest.raises(InvalidManagedJobError):
        queue.enqueue("not a managed job")


def test_enqueue_rejects_invalid_mutated_job(queue, configuration):
    managed = make_managed_job(configuration)
    managed.job.category = "sale"

    with pytest.raises(InvalidManagedJobError):
        queue.enqueue(managed)

    assert queue.list_jobs() == ()


def test_enqueue_rejects_duplicate_job_id(queue, configuration):
    job_id = uuid4()
    first = make_managed_job(
        configuration,
        job_id=job_id,
    )
    second = make_managed_job(
        configuration,
        job_id=job_id,
    )

    queue.enqueue(first)

    with pytest.raises(DuplicateJobIdError):
        queue.enqueue(second)

    assert queue.list_jobs() == (first,)


def test_duplicate_detection_uses_uuid_not_object_identity(
    queue,
    configuration,
):
    job_id = uuid4()
    first = make_managed_job(configuration, job_id=job_id)
    second = make_managed_job(configuration, job_id=job_id)

    assert first is not second
    assert first.job is not second.job

    queue.enqueue(first)

    with pytest.raises(DuplicateJobIdError):
        queue.enqueue(second)


def test_remove_drops_only_target_and_preserves_order(
    queue,
    configuration,
):
    first, second, third = [
        make_managed_job(configuration)
        for _ in range(3)
    ]

    for managed in (first, second, third):
        queue.enqueue(managed)

    removed = queue.remove(second.job.id)

    assert removed is second
    assert queue.list_jobs() == (first, third)


def test_remove_does_not_mutate_job_record(queue, configuration):
    managed = make_managed_job(configuration)
    original_status = managed.job.status
    original_updated_at = managed.job.updated_at
    original_created_at = managed.job.created_at
    original_id = managed.job.id

    queue.enqueue(managed)
    removed = queue.remove(managed.job.id)

    assert removed is managed
    assert managed.job.status == original_status
    assert managed.job.updated_at == original_updated_at
    assert managed.job.created_at == original_created_at
    assert managed.job.id == original_id


def test_remove_rejects_unknown_uuid(queue):
    with pytest.raises(JobNotFoundError):
        queue.remove(uuid4())


@pytest.mark.parametrize("job_id", ["not-a-uuid", None, [], 123])
def test_remove_rejects_non_uuid_ids(queue, job_id):
    with pytest.raises(JobNotFoundError):
        queue.remove(job_id)


def test_reorder_moves_job_forward(queue, configuration):
    first, second, third = [
        make_managed_job(configuration)
        for _ in range(3)
    ]

    for managed in (first, second, third):
        queue.enqueue(managed)

    queue.reorder(third.job.id, 1)

    assert queue.list_jobs() == (first, third, second)


def test_reorder_moves_job_backward(queue, configuration):
    first, second, third = [
        make_managed_job(configuration)
        for _ in range(3)
    ]

    for managed in (first, second, third):
        queue.enqueue(managed)

    queue.reorder(first.job.id, 2)

    assert queue.list_jobs() == (second, third, first)


def test_reorder_moves_job_to_front(queue, configuration):
    first, second, third = [
        make_managed_job(configuration)
        for _ in range(3)
    ]

    for managed in (first, second, third):
        queue.enqueue(managed)

    queue.reorder(third.job.id, 0)

    assert queue.list_jobs() == (third, first, second)


def test_reorder_moves_job_to_end(queue, configuration):
    first, second, third = [
        make_managed_job(configuration)
        for _ in range(3)
    ]

    for managed in (first, second, third):
        queue.enqueue(managed)

    queue.reorder(first.job.id, 2)

    assert queue.list_jobs() == (second, third, first)


def test_reorder_same_position_is_noop(queue, configuration):
    first, second = [
        make_managed_job(configuration)
        for _ in range(2)
    ]

    queue.enqueue(first)
    queue.enqueue(second)

    before = queue.list_jobs()
    queue.reorder(second.job.id, 1)

    assert queue.list_jobs() == before


def test_reorder_rejects_unknown_uuid(queue):
    with pytest.raises(JobNotFoundError):
        queue.reorder(uuid4(), 0)


@pytest.mark.parametrize("job_id", ["not-a-uuid", None, [], 123])
def test_reorder_rejects_non_uuid_ids(queue, job_id):
    with pytest.raises(JobNotFoundError):
        queue.reorder(job_id, 0)


@pytest.mark.parametrize(
    "position",
    [
        True,
        False,
        -1,
        1.5,
        "1",
        None,
        2,
    ],
)
def test_reorder_rejects_invalid_positions(
    queue,
    configuration,
    position,
):
    managed = make_managed_job(configuration)
    queue.enqueue(managed)

    with pytest.raises(InvalidQueuePositionError):
        queue.reorder(managed.job.id, position)


def test_reorder_rejects_position_equal_to_queue_length(
    queue,
    configuration,
):
    first, second = [
        make_managed_job(configuration)
        for _ in range(2)
    ]
    queue.enqueue(first)
    queue.enqueue(second)

    with pytest.raises(InvalidQueuePositionError):
        queue.reorder(first.job.id, 2)


def test_peek_returns_none_when_empty(queue):
    assert queue.peek() is None


def test_peek_returns_head_without_removing_it(queue, configuration):
    first, second = [
        make_managed_job(configuration)
        for _ in range(2)
    ]
    queue.enqueue(first)
    queue.enqueue(second)

    assert queue.peek() is first
    assert queue.list_jobs() == (first, second)
    assert queue.peek() is first


def test_list_jobs_returns_tuple_snapshot(queue, configuration):
    first, second = [
        make_managed_job(configuration)
        for _ in range(2)
    ]
    queue.enqueue(first)
    queue.enqueue(second)

    snapshot = queue.list_jobs()

    assert isinstance(snapshot, tuple)
    assert snapshot == (first, second)

    with pytest.raises(AttributeError):
        snapshot.append(make_managed_job(configuration))


def test_list_jobs_snapshot_is_insulated_from_reordering(
    queue,
    configuration,
):
    first, second, third = [
        make_managed_job(configuration)
        for _ in range(3)
    ]

    for managed in (first, second, third):
        queue.enqueue(managed)

    snapshot = queue.list_jobs()
    queue.reorder(third.job.id, 0)

    assert snapshot == (first, second, third)
    assert queue.list_jobs() == (third, first, second)


def test_list_jobs_returns_fresh_snapshot(queue, configuration):
    managed = make_managed_job(configuration)
    queue.enqueue(managed)

    first_snapshot = queue.list_jobs()
    second_snapshot = queue.list_jobs()

    assert first_snapshot == second_snapshot
    assert first_snapshot is not second_snapshot
