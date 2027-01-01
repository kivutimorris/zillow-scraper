"""Tests for the Job Management Service contract."""

import pytest

from engine.contracts import (
    InvalidJobLineageError,
    InvalidJobOperationError,
    Job,
    JobCategory,
    JobConfigurationSnapshot,
    JobCreationType,
    JobMode,
    JobStatus,
    ManagedJob,
)
from engine.services import JobManagementService


# ---------------------------------------------------------------------------
# Test helpers
# ---------------------------------------------------------------------------


@pytest.fixture
def service():
    return JobManagementService()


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


def make_job(
    *,
    category=JobCategory.SALE,
    mode=JobMode.LOCAL,
    status=JobStatus.QUEUED,
    creation_type=JobCreationType.INITIAL,
    parent_job_id=None,
    source_job_id=None,
    attempt_number=1,
    cancellation_requested=None,
):
    if cancellation_requested is None:
        cancellation_requested = status == JobStatus.CANCELLED

    return Job(
        category=category,
        mode=mode,
        status=status,
        creation_type=creation_type,
        parent_job_id=parent_job_id,
        source_job_id=source_job_id,
        attempt_number=attempt_number,
        cancellation_requested=cancellation_requested,
    )


def make_managed_job(
    *,
    configuration=None,
    **job_kwargs,
):
    if configuration is None:
        configuration = JobConfigurationSnapshot.from_mapping(
            "1.0",
            {"property_type": "houses"},
        )

    return ManagedJob(
        job=make_job(**job_kwargs),
        configuration=configuration,
    )


def make_failed_job(**kwargs):
    return make_managed_job(
        status=JobStatus.FAILED,
        **kwargs,
    )


def make_completed_job(**kwargs):
    return make_managed_job(
        status=JobStatus.COMPLETED,
        **kwargs,
    )


def make_cancelled_job(**kwargs):
    return make_managed_job(
        status=JobStatus.CANCELLED,
        **kwargs,
    )


def make_retry_job(parent, source):
    return make_managed_job(
        category=parent.job.category,
        mode=parent.job.mode,
        creation_type=JobCreationType.RETRY,
        parent_job_id=parent.job.id,
        source_job_id=source.job.id,
        attempt_number=parent.job.attempt_number + 1,
    )


# ---------------------------------------------------------------------------
# Configuration snapshot contract
# ---------------------------------------------------------------------------


def test_snapshot_can_be_created_from_mapping():
    snapshot = JobConfigurationSnapshot.from_mapping(
        "1.0",
        {"min_price": 100000},
    )

    assert snapshot.schema_version == "1.0"
    assert snapshot.to_mapping() == {"min_price": 100000}


def test_snapshot_payload_is_deterministic():
    first = JobConfigurationSnapshot.from_mapping(
        "1.0",
        {"a": 1, "b": 2},
    )
    second = JobConfigurationSnapshot.from_mapping(
        "1.0",
        {"b": 2, "a": 1},
    )

    assert first.payload == second.payload


def test_snapshot_returns_a_fresh_mapping():
    snapshot = JobConfigurationSnapshot.from_mapping(
        "1.0",
        {"min_price": 100000},
    )

    first = snapshot.to_mapping()
    first["min_price"] = 999999

    assert snapshot.to_mapping()["min_price"] == 100000


def test_snapshot_is_immutable():
    snapshot = JobConfigurationSnapshot.from_mapping(
        "1.0",
        {"min_price": 100000},
    )

    with pytest.raises(AttributeError):
        snapshot.payload = "{}"


@pytest.mark.parametrize(
    "schema_version",
    ["", " ", None, 1],
)
def test_snapshot_rejects_invalid_schema_version(schema_version):
    with pytest.raises(ValueError, match="schema_version"):
        JobConfigurationSnapshot(
            schema_version=schema_version,
            payload="{}",
        )


@pytest.mark.parametrize(
    "payload",
    [
        "",
        "not-json",
        "[]",
        "null",
        '"string"',
        "123",
    ],
)
def test_snapshot_rejects_invalid_payload(payload):
    with pytest.raises(ValueError):
        JobConfigurationSnapshot(
            schema_version="1.0",
            payload=payload,
        )


def test_snapshot_rejects_non_json_configuration_values():
    with pytest.raises(ValueError, match="JSON-compatible"):
        JobConfigurationSnapshot.from_mapping(
            "1.0",
            {"invalid": object()},
        )

@pytest.mark.parametrize(
    "configuration",
    [
        {1: "invalid"},
        {"nested": {1: "invalid"}},
        {"items": [{1: "invalid"}]},
    ],
)
def test_snapshot_rejects_non_string_mapping_keys(configuration):
    with pytest.raises(ValueError, match="keys must be strings"):
        JobConfigurationSnapshot.from_mapping(
            "1.0",
            configuration,
        )


@pytest.mark.parametrize(
    "constant",
    [
        "NaN",
        "Infinity",
        "-Infinity",
    ],
)
def test_snapshot_rejects_non_standard_json_constants(constant):
    with pytest.raises(ValueError, match="valid JSON"):
        JobConfigurationSnapshot(
            schema_version="1.0",
            payload=f'{{"value": {constant}}}',
        )

@pytest.mark.parametrize(
    "value",
    [
        float("nan"),
        float("inf"),
        float("-inf"),
    ],
)
def test_snapshot_rejects_non_finite_numeric_values(value):
    with pytest.raises(ValueError, match="JSON-compatible"):
        JobConfigurationSnapshot.from_mapping(
            "1.0",
            {"value": value},
        )

# ---------------------------------------------------------------------------
# ManagedJob contract
# ---------------------------------------------------------------------------


def test_managed_job_associates_job_and_configuration(configuration):
    job = make_job()

    managed = ManagedJob(
        job=job,
        configuration=configuration,
    )

    assert managed.job is job
    assert managed.configuration is configuration


def test_managed_job_rejects_invalid_job(configuration):
    with pytest.raises(ValueError, match="Job instance"):
        ManagedJob(
            job="not-a-job",
            configuration=configuration,
        )


def test_managed_job_rejects_invalid_configuration():
    with pytest.raises(ValueError, match="JobConfigurationSnapshot"):
        ManagedJob(
            job=make_job(),
            configuration={},
        )


# ---------------------------------------------------------------------------
# Initial job creation
# ---------------------------------------------------------------------------


def test_create_initial_job_creates_queued_job(service, configuration):
    managed = service.create_initial_job(
        category=JobCategory.SALE,
        mode=JobMode.LOCAL,
        configuration=configuration,
    )

    assert managed.job.category == JobCategory.SALE
    assert managed.job.mode == JobMode.LOCAL
    assert managed.job.status == JobStatus.QUEUED
    assert managed.job.creation_type == JobCreationType.INITIAL
    assert managed.job.attempt_number == 1
    assert managed.job.parent_job_id is None
    assert managed.job.source_job_id is None
    assert managed.configuration is configuration


@pytest.mark.parametrize("category", list(JobCategory))
def test_create_initial_job_supports_all_categories(
    service,
    configuration,
    category,
):
    managed = service.create_initial_job(
        category=category,
        mode=JobMode.LOCAL,
        configuration=configuration,
    )

    assert managed.job.category == category


@pytest.mark.parametrize("mode", list(JobMode))
def test_create_initial_job_supports_all_modes(
    service,
    configuration,
    mode,
):
    managed = service.create_initial_job(
        category=JobCategory.SALE,
        mode=mode,
        configuration=configuration,
    )

    assert managed.job.mode == mode


# ---------------------------------------------------------------------------
# Retry
# ---------------------------------------------------------------------------


def test_retry_creates_new_job(service, configuration):
    source = make_managed_job(configuration=configuration)
    failed = make_failed_job(
        configuration=configuration,
        creation_type=JobCreationType.RETRY,
        parent_job_id=source.job.id,
        source_job_id=source.job.id,
        attempt_number=2,
    )

    retried = service.retry_job(
        parent=failed,
        source=source,
    )

    assert retried.job.id != failed.job.id
    assert retried.job.status == JobStatus.QUEUED
    assert retried.job.creation_type == JobCreationType.RETRY
    assert retried.job.parent_job_id == failed.job.id
    assert retried.job.source_job_id == source.job.id
    assert retried.job.attempt_number == 3


def test_retry_inherits_parent_configuration(service, configuration):
    source = make_managed_job(configuration=configuration)
    failed = make_failed_job(
        configuration=configuration,
        creation_type=JobCreationType.RETRY,
        parent_job_id=source.job.id,
        source_job_id=source.job.id,
        attempt_number=2,
    )

    retried = service.retry_job(
        parent=failed,
        source=source,
    )

    assert retried.configuration == failed.configuration


@pytest.mark.parametrize(
    "status",
    [
        JobStatus.QUEUED,
        JobStatus.PREPARING,
        JobStatus.RUNNING,
        JobStatus.PAUSED,
        JobStatus.COMPLETED,
        JobStatus.CANCELLED,
    ],
)
def test_retry_rejects_non_failed_parent(
    service,
    configuration,
    status,
):
    source = make_managed_job(configuration=configuration)
    parent = make_managed_job(
        configuration=configuration,
        status=status,
    )

    with pytest.raises(InvalidJobOperationError):
        service.retry_job(parent=parent, source=source)


def test_retry_increments_attempt_from_immediate_parent(service, configuration):
    root = make_managed_job(configuration=configuration)
    second = make_managed_job(
        configuration=configuration,
        status=JobStatus.FAILED,
        creation_type=JobCreationType.RETRY,
        parent_job_id=root.job.id,
        source_job_id=root.job.id,
        attempt_number=2,
    )
    third = make_managed_job(
        configuration=configuration,
        status=JobStatus.FAILED,
        creation_type=JobCreationType.RETRY,
        parent_job_id=second.job.id,
        source_job_id=root.job.id,
        attempt_number=3,
    )

    retried = service.retry_job(
        parent=third,
        source=root,
    )

    assert retried.job.attempt_number == 4
    assert retried.job.parent_job_id == third.job.id
    assert retried.job.source_job_id == root.job.id


# ---------------------------------------------------------------------------
# Run Again
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "status",
    [
        JobStatus.COMPLETED,
        JobStatus.CANCELLED,
    ],
)
def test_run_again_accepts_completed_and_cancelled_jobs(
    service,
    configuration,
    status,
):
    parent = make_managed_job(
        configuration=configuration,
        status=status,
    )

    rerun = service.run_again(
        parent=parent,
        source=parent,
    )

    assert rerun.job.id != parent.job.id
    assert rerun.job.status == JobStatus.QUEUED
    assert rerun.job.creation_type == JobCreationType.RUN_AGAIN
    assert rerun.job.parent_job_id == parent.job.id
    assert rerun.job.source_job_id == parent.job.id
    assert rerun.job.attempt_number == 1


@pytest.mark.parametrize(
    "status",
    [
        JobStatus.QUEUED,
        JobStatus.PREPARING,
        JobStatus.RUNNING,
        JobStatus.PAUSED,
        JobStatus.FAILED,
    ],
)
def test_run_again_rejects_invalid_source_status(
    service,
    configuration,
    status,
):
    parent = make_managed_job(
        configuration=configuration,
        status=status,
    )

    with pytest.raises(InvalidJobOperationError):
        service.run_again(parent=parent, source=parent)


def test_run_again_inherits_parent_configuration(service, configuration):
    parent = make_managed_job(configuration=configuration)
    parent.job.status = JobStatus.COMPLETED

    rerun = service.run_again(
        parent=parent,
        source=parent,
    )

    assert rerun.configuration == parent.configuration


# ---------------------------------------------------------------------------
# Edited jobs
# ---------------------------------------------------------------------------


@pytest.mark.parametrize(
    "status",
    [
        JobStatus.QUEUED,
        JobStatus.COMPLETED,
        JobStatus.FAILED,
        JobStatus.CANCELLED,
    ],
)
def test_edit_accepts_allowed_parent_statuses(
    service,
    configuration,
    status,
):
    parent = make_managed_job(
        configuration=configuration,
        status=status,
    )
    edited_configuration = JobConfigurationSnapshot.from_mapping(
        "1.0",
        {"property_type": "apartments"},
    )

    edited = service.create_edited_job(
        parent=parent,
        source=parent,
        configuration=edited_configuration,
    )

    assert edited.job.id != parent.job.id
    assert edited.job.status == JobStatus.QUEUED
    assert edited.job.creation_type == JobCreationType.EDIT
    assert edited.job.parent_job_id == parent.job.id
    assert edited.job.source_job_id == parent.job.id
    assert edited.job.attempt_number == 1
    assert edited.configuration == edited_configuration


@pytest.mark.parametrize(
    "status",
    [
        JobStatus.PREPARING,
        JobStatus.RUNNING,
        JobStatus.PAUSED,
    ],
)
def test_edit_rejects_active_parent_statuses(
    service,
    configuration,
    status,
):
    parent = make_managed_job(
        configuration=configuration,
        status=status,
    )

    edited_configuration = JobConfigurationSnapshot.from_mapping(
        "1.0",
        {"property_type": "apartments"},
    )

    with pytest.raises(InvalidJobOperationError):
        service.create_edited_job(
            parent=parent,
            source=parent,
            configuration=edited_configuration,
        )

def test_edit_does_not_change_original_configuration(
    service,
    configuration,
):
    parent = make_managed_job(configuration=configuration)

    original_configuration = parent.configuration.to_mapping()

    edited_configuration = JobConfigurationSnapshot.from_mapping(
        "1.0",
        {"property_type": "apartments"},
    )

    edited = service.create_edited_job(
        parent=parent,
        source=parent,
        configuration=edited_configuration,
    )

    assert parent.configuration.to_mapping() == original_configuration

    assert edited.configuration.to_mapping() == {
        "property_type": "apartments",
    }

    assert parent.configuration is not edited.configuration


# ---------------------------------------------------------------------------
# Lineage validation
# ---------------------------------------------------------------------------


def test_service_rejects_unrelated_source_job(service, configuration):
    parent = make_failed_job(configuration=configuration)
    unrelated_source = make_managed_job(configuration=configuration)

    with pytest.raises(InvalidJobLineageError):
        service.retry_job(
            parent=parent,
            source=unrelated_source,
        )


def test_service_rejects_non_initial_root_job(service, configuration):
    root = make_managed_job(configuration=configuration)
    invalid_source = make_managed_job(
        configuration=configuration,
        creation_type=JobCreationType.EDIT,
        parent_job_id=root.job.id,
        source_job_id=root.job.id,
    )
    parent = make_failed_job(
        configuration=configuration,
        creation_type=JobCreationType.RETRY,
        parent_job_id=invalid_source.job.id,
        source_job_id=root.job.id,
        attempt_number=2,
    )

    with pytest.raises(InvalidJobLineageError):
        service.retry_job(
            parent=parent,
            source=invalid_source,
        )


def test_service_rejects_category_mismatch(service, configuration):
    parent = make_failed_job(
        configuration=configuration,
        category=JobCategory.RENT,
    )
    source = make_managed_job(
        configuration=configuration,
        category=JobCategory.SALE,
    )

    with pytest.raises(InvalidJobLineageError):
        service.retry_job(parent=parent, source=source)


def test_service_rejects_mode_mismatch(service, configuration):
    parent = make_failed_job(
        configuration=configuration,
        mode=JobMode.CLOUD,
    )
    source = make_managed_job(
        configuration=configuration,
        mode=JobMode.LOCAL,
    )

    with pytest.raises(InvalidJobLineageError):
        service.retry_job(parent=parent, source=source)


# ---------------------------------------------------------------------------
# Execution history preservation
# ---------------------------------------------------------------------------


def test_retry_does_not_mutate_parent_or_source(service, configuration):
    source = make_managed_job(configuration=configuration)
    parent = make_failed_job(
        configuration=configuration,
        creation_type=JobCreationType.RETRY,
        parent_job_id=source.job.id,
        source_job_id=source.job.id,
        attempt_number=2,
    )

    original_parent_status = parent.job.status
    original_parent_id = parent.job.id
    original_source_id = source.job.id

    retried = service.retry_job(
        parent=parent,
        source=source,
    )

    assert parent.job.status == original_parent_status
    assert parent.job.id == original_parent_id
    assert source.job.id == original_source_id
    assert retried.job.id not in {
        parent.job.id,
        source.job.id,
    }


def test_run_again_does_not_mutate_original_job(service, configuration):
    parent = make_completed_job(configuration=configuration)
    original_status = parent.job.status

    rerun = service.run_again(
        parent=parent,
        source=parent,
    )

    assert parent.job.status == original_status
    assert rerun.job.id != parent.job.id


def test_edit_does_not_mutate_original_job(service, configuration):
    parent = make_managed_job(configuration=configuration)
    edited_configuration = JobConfigurationSnapshot.from_mapping(
        "1.0",
        {"property_type": "townhomes"},
    )
    original_id = parent.job.id
    original_configuration = parent.configuration

    edited = service.create_edited_job(
        parent=parent,
        source=parent,
        configuration=edited_configuration,
    )

    assert parent.job.id == original_id
    assert parent.configuration is original_configuration
    assert edited.job.id != original_id


def test_derived_jobs_inherit_category_and_mode(service, configuration):
    parent = make_failed_job(
        configuration=configuration,
        category=JobCategory.RENT,
        mode=JobMode.CLOUD,
    )

    retried = service.retry_job(
        parent=parent,
        source=parent,
    )

    assert retried.job.category == JobCategory.RENT
    assert retried.job.mode == JobMode.CLOUD

# ---------------------------------------------------------------------------
# Managed job validation at service boundaries
# ---------------------------------------------------------------------------


def test_service_rejects_invalid_mutated_parent_job(service, configuration):
    source = make_managed_job(configuration=configuration)
    parent = make_failed_job(
        configuration=configuration,
        creation_type=JobCreationType.RETRY,
        parent_job_id=source.job.id,
        source_job_id=source.job.id,
        attempt_number=2,
    )

    # ManagedJob is frozen, but its contained Job remains mutable.
    parent.job.attempt_number = 1

    with pytest.raises(
        InvalidJobOperationError,
        match="parent contains an invalid Job",
    ):
        service.retry_job(parent=parent, source=source)


def test_service_rejects_invalid_mutated_source_job(service, configuration):
    source = make_managed_job(configuration=configuration)
    parent = make_failed_job(
        configuration=configuration,
        creation_type=JobCreationType.RETRY,
        parent_job_id=source.job.id,
        source_job_id=source.job.id,
        attempt_number=2,
    )

    # A mutated enum field must not bypass the source contract validation.
    source.job.category = "sale"

    with pytest.raises(
        InvalidJobOperationError,
        match="source contains an invalid Job",
    ):
        service.retry_job(parent=parent, source=source)


def test_service_accepts_valid_job_after_status_and_progress_updates(
    service,
    configuration,
):
    parent = make_managed_job(configuration=configuration)
    parent.job.total_items = 2
    parent.job.transition_to(JobStatus.PREPARING)
    parent.job.transition_to(JobStatus.RUNNING)
    parent.job.update_progress(1)
    parent.job.transition_to(JobStatus.COMPLETED)

    rerun = service.run_again(parent=parent, source=parent)

    assert parent.job.status == JobStatus.COMPLETED
    assert parent.job.processed_items == 1
    assert parent.job.progress == 50.0
    assert rerun.job.status == JobStatus.QUEUED
    assert rerun.job.creation_type == JobCreationType.RUN_AGAIN

