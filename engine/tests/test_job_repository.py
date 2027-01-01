"""Tests for the SQLite job repository."""

import sqlite3
import json
from datetime import datetime, timedelta, timezone
from uuid import uuid4

import pytest

from engine.contracts import (
    Job,
    JobCategory,
    JobConfigurationSnapshot,
    JobCreationType,
    JobMode,
    JobStatus,
    ManagedJob,
)
from engine.contracts.job_repository import (
    CorruptJobRecordError,
    DuplicatePersistedJobError,
    InvalidManagedJobForPersistenceError,
    JobPersistenceError,
    PersistedJobNotFoundError,
)
from engine.services.job_repository import SQLiteJobRepository


@pytest.fixture
def repository(tmp_path):
    repo = SQLiteJobRepository(tmp_path / "jobs.sqlite3")
    yield repo
    repo.close()


@pytest.fixture
def configuration():
    return JobConfigurationSnapshot.from_mapping(
        "1.0",
        {
            "property_type": "houses",
            "min_price": 100000,
            "max_price": 500000,
        },
    )


def make_managed_job(
    *,
    configuration=None,
    category=JobCategory.SALE,
    mode=JobMode.LOCAL,
    status=JobStatus.QUEUED,
    **job_kwargs,
):
    if configuration is None:
        configuration = JobConfigurationSnapshot.from_mapping(
            "1.0",
            {"property_type": "houses"},
        )

    if status == JobStatus.CANCELLED:
        job_kwargs.setdefault("cancellation_requested", True)

    job = Job(
        category=category,
        mode=mode,
        status=status,
        **job_kwargs,
    )

    return ManagedJob(
        job=job,
        configuration=configuration,
    )


def test_repository_implements_contract(repository):
    from engine.contracts.job_repository import JobRepository

    assert isinstance(repository, JobRepository)


def test_create_and_get_job(repository, configuration):
    managed = make_managed_job(configuration=configuration)

    repository.create(managed)
    retrieved = repository.get(managed.job.id)

    assert retrieved.job.id == managed.job.id
    assert retrieved.job.category == managed.job.category
    assert retrieved.job.mode == managed.job.mode
    assert retrieved.job.status == managed.job.status
    assert retrieved.configuration == configuration


def test_round_trip_preserves_all_job_fields(repository, configuration):
    created_at = datetime(2026, 12, 20, 10, 30, tzinfo=timezone.utc)
    updated_at = created_at + timedelta(minutes=5)

    managed = make_managed_job(
        configuration=configuration,
        category=JobCategory.RENT,
        mode=JobMode.CLOUD,
        status=JobStatus.RUNNING,
        total_items=100,
        processed_items=35,
        cancellation_requested=True,
        created_at=created_at,
        updated_at=updated_at,
    )

    repository.create(managed)
    retrieved = repository.get(managed.job.id)

    assert retrieved.job.id == managed.job.id
    assert retrieved.job.category == JobCategory.RENT
    assert retrieved.job.mode == JobMode.CLOUD
    assert retrieved.job.status == JobStatus.RUNNING
    assert retrieved.job.total_items == 100
    assert retrieved.job.processed_items == 35
    assert retrieved.job.progress == 35.0
    assert retrieved.job.cancellation_requested is True
    assert retrieved.job.created_at == created_at
    assert retrieved.job.updated_at == updated_at
    assert retrieved.job.attempt_number == 1
    assert retrieved.job.creation_type == JobCreationType.INITIAL


@pytest.mark.parametrize(
    "status",
    list(JobStatus),
)
def test_round_trip_preserves_each_job_status(repository, status):
    managed = make_managed_job(
        status=status,
        total_items=10,
        processed_items=0,
    )

    repository.create(managed)
    retrieved = repository.get(managed.job.id)

    assert retrieved.job.status == status


def test_round_trip_preserves_cancellation_request(repository):
    managed = make_managed_job()
    managed.job.request_cancellation()

    repository.create(managed)
    retrieved = repository.get(managed.job.id)

    assert retrieved.job.cancellation_requested is True
    assert retrieved.job.status == JobStatus.QUEUED


def test_round_trip_preserves_derived_job_lineage(
    repository,
    configuration,
):
    root = make_managed_job(configuration=configuration)

    derived = make_managed_job(
        configuration=configuration,
        creation_type=JobCreationType.RETRY,
        parent_job_id=root.job.id,
        source_job_id=root.job.id,
        attempt_number=2,
        status=JobStatus.FAILED,
    )

    repository.create(root)
    repository.create(derived)

    retrieved = repository.get(derived.job.id)

    assert retrieved.job.creation_type == JobCreationType.RETRY
    assert retrieved.job.parent_job_id == root.job.id
    assert retrieved.job.source_job_id == root.job.id
    assert retrieved.job.attempt_number == 2


def test_create_rejects_duplicate_job_id(repository):
    managed = make_managed_job()

    repository.create(managed)

    replacement = ManagedJob(
        job=Job(
            id=managed.job.id,
            category=JobCategory.RENT,
            mode=JobMode.CLOUD,
            status=JobStatus.QUEUED,
        ),
        configuration=JobConfigurationSnapshot.from_mapping(
            "1.0",
            {"property_type": "apartments"},
        ),
    )

    with pytest.raises(DuplicatePersistedJobError):
        repository.create(replacement)

    # The original record must remain unchanged.
    retrieved = repository.get(managed.job.id)
    assert retrieved.job.category == JobCategory.SALE


def test_get_rejects_missing_job(repository):
    with pytest.raises(PersistedJobNotFoundError):
        repository.get(uuid4())


def test_get_rejects_non_uuid_id(repository):
    with pytest.raises(PersistedJobNotFoundError):
        repository.get("not-a-uuid")


def test_update_persists_job_status_and_progress(
    repository,
    configuration,
):
    managed = make_managed_job(
        configuration=configuration,
        total_items=100,
    )
    repository.create(managed)

    managed.job.transition_to(JobStatus.PREPARING)
    managed.job.transition_to(JobStatus.RUNNING)
    managed.job.update_progress(25)

    repository.update(managed)

    retrieved = repository.get(managed.job.id)

    assert retrieved.job.status == JobStatus.RUNNING
    assert retrieved.job.processed_items == 25
    assert retrieved.job.progress == 25.0
    assert retrieved.job.updated_at == managed.job.updated_at


def test_update_persists_changed_configuration(repository):
    managed = make_managed_job()
    repository.create(managed)

    updated_configuration = JobConfigurationSnapshot.from_mapping(
        "2.0",
        {"property_type": "apartments"},
    )

    updated = ManagedJob(
        job=managed.job,
        configuration=updated_configuration,
    )

    repository.update(updated)

    retrieved = repository.get(managed.job.id)

    assert retrieved.configuration.schema_version == "2.0"
    assert retrieved.configuration.to_mapping() == {
        "property_type": "apartments",
    }


def test_update_rejects_missing_job(repository):
    managed = make_managed_job()

    with pytest.raises(PersistedJobNotFoundError):
        repository.update(managed)


def test_update_does_not_create_a_missing_record(repository):
    managed = make_managed_job()

    with pytest.raises(PersistedJobNotFoundError):
        repository.update(managed)

    assert repository.list_all() == ()


def test_list_all_returns_persisted_jobs(repository):
    first = make_managed_job(category=JobCategory.SALE)
    second = make_managed_job(category=JobCategory.RENT)
    third = make_managed_job(category=JobCategory.SOLD)

    for managed in (first, second, third):
        repository.create(managed)

    retrieved = repository.list_all()

    assert len(retrieved) == 3
    assert {item.job.id for item in retrieved} == {
        first.job.id,
        second.job.id,
        third.job.id,
    }


def test_list_all_returns_an_immutable_snapshot(repository):
    repository.create(make_managed_job())

    first = repository.list_all()
    second = repository.list_all()

    assert first == second
    assert first is not second
    assert isinstance(first, tuple)


def test_empty_repository_returns_empty_tuple(repository):
    assert repository.list_all() == ()


def test_repository_rejects_invalid_managed_job(repository):
    with pytest.raises(InvalidManagedJobForPersistenceError):
        repository.create("not-a-managed-job")


def test_repository_rejects_corrupted_mutable_job(repository):
    managed = make_managed_job()
    managed.job.status = "invalid"

    with pytest.raises(InvalidManagedJobForPersistenceError):
        repository.create(managed)


def test_repository_rejects_corrupted_database_record(repository):
    managed = make_managed_job()
    repository.create(managed)

    repository._connection.execute(
        """
        UPDATE jobs
        SET job_data = ?
        WHERE id = ?
        """,
        ("not-json", str(managed.job.id)),
    )
    repository._connection.commit()

    with pytest.raises(CorruptJobRecordError):
        repository.get(managed.job.id)


def test_repository_rejects_record_with_invalid_job_fields(repository):
    managed = make_managed_job()
    repository.create(managed)

    repository._connection.execute(
        """
        UPDATE jobs
        SET job_data = ?
        WHERE id = ?
        """,
        ('{"id": "invalid"}', str(managed.job.id)),
    )
    repository._connection.commit()

    with pytest.raises(CorruptJobRecordError):
        repository.get(managed.job.id)


def test_update_rolls_back_when_database_rejects_change(
    repository,
):
    managed = make_managed_job()
    repository.create(managed)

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

    managed.job.request_cancellation()

    with pytest.raises(JobPersistenceError):
        repository.update(managed)

    # Failed update must leave the stored record untouched.
    retrieved = repository.get(managed.job.id)
    assert retrieved.job.cancellation_requested is False


def test_repository_can_be_reopened_after_close(tmp_path):
    database_path = tmp_path / "jobs.sqlite3"
    managed = make_managed_job()

    first_repository = SQLiteJobRepository(database_path)
    first_repository.create(managed)
    first_repository.close()

    second_repository = SQLiteJobRepository(database_path)
    try:
        retrieved = second_repository.get(managed.job.id)
        assert retrieved.job.id == managed.job.id
    finally:
        second_repository.close()


def test_closed_repository_rejects_operations(repository):
    repository.close()

    with pytest.raises(JobPersistenceError, match="closed"):
        repository.list_all()


def test_close_is_idempotent(repository):
    repository.close()
    repository.close()


def test_repository_context_manager_closes_connection(tmp_path):
    database_path = tmp_path / "context.sqlite3"

    with SQLiteJobRepository(database_path) as repo:
        assert repo.list_all() == ()

    with pytest.raises(JobPersistenceError, match="closed"):
        repo.list_all()

@pytest.mark.parametrize(
    ("status", "failure_reason"),
    [
        (JobStatus.QUEUED, None),
        (JobStatus.FAILED, None),
        (JobStatus.FAILED, "interrupted_by_restart"),
    ],
)
def test_round_trip_preserves_failure_reason(
    repository,
    status,
    failure_reason,
):
    managed = make_managed_job(
        status=status,
        failure_reason=failure_reason,
    )

    repository.create(managed)
    retrieved = repository.get(managed.job.id)

    assert retrieved.job.failure_reason == failure_reason


def test_repository_deserializes_legacy_record_without_failure_reason(
    repository,
):
    managed = make_managed_job(status=JobStatus.FAILED)
    repository.create(managed)

    row = repository._connection.execute(
        "SELECT job_data FROM jobs WHERE id = ?",
        (str(managed.job.id),),
    ).fetchone()

    legacy_data = json.loads(row["job_data"])
    legacy_data.pop("failure_reason", None)

    repository._connection.execute(
        "UPDATE jobs SET job_data = ? WHERE id = ?",
        (
            json.dumps(legacy_data),
            str(managed.job.id),
        ),
    )
    repository._connection.commit()

    retrieved = repository.get(managed.job.id)

    assert retrieved.job.status == JobStatus.FAILED
    assert retrieved.job.failure_reason is None


@pytest.mark.parametrize(
    "mutate",
    [
        lambda data: data.update({"failure_reason": 123}),
        lambda data: data.update({"unexpected_field": "unexpected"}),
    ],
)
def test_repository_rejects_invalid_failure_reason_or_unknown_field(
    repository,
    mutate,
):
    managed = make_managed_job(status=JobStatus.FAILED)
    repository.create(managed)

    row = repository._connection.execute(
        "SELECT job_data FROM jobs WHERE id = ?",
        (str(managed.job.id),),
    ).fetchone()

    data = json.loads(row["job_data"])
    mutate(data)

    repository._connection.execute(
        "UPDATE jobs SET job_data = ? WHERE id = ?",
        (
            json.dumps(data),
            str(managed.job.id),
        ),
    )
    repository._connection.commit()

    with pytest.raises(CorruptJobRecordError):
        repository.get(managed.job.id)