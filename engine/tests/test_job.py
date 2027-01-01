"""Tests for the shared job contract."""

from datetime import datetime, timedelta, timezone
from uuid import UUID, uuid4

import pytest

from engine.contracts import (
    Job,
    JobCategory,
    JobCreationType,
    JobMode,
    JobStatus,
)


def make_job(
    *,
    category=JobCategory.SALE,
    mode=JobMode.LOCAL,
    status=JobStatus.QUEUED,
    **kwargs,
):
    """Build a job with explicit required constructor arguments."""

    return Job(
        category=category,
        mode=mode,
        status=status,
        **kwargs,
    )


# ---------------------------------------------------------------------------
# Construction and defaults
# ---------------------------------------------------------------------------


def test_job_uses_expected_defaults():
    job = make_job()

    assert isinstance(job.id, UUID)
    assert job.status == JobStatus.QUEUED
    assert job.mode == JobMode.LOCAL
    assert job.total_items == 0
    assert job.processed_items == 0
    assert job.cancellation_requested is False
    assert job.attempt_number == 1
    assert job.creation_type == JobCreationType.INITIAL
    assert job.parent_job_id is None
    assert job.source_job_id is None
    assert job.progress == 0.0


def test_job_requires_mode_and_status():
    with pytest.raises(TypeError):
        Job(category=JobCategory.SALE)


def test_job_accepts_all_categories():
    for category in JobCategory:
        job = make_job(category=category)
        assert job.category == category


def test_job_accepts_cloud_mode():
    job = make_job(
        category=JobCategory.RENT,
        mode=JobMode.CLOUD,
    )

    assert job.mode == JobMode.CLOUD


def test_each_job_receives_a_unique_id():
    first = make_job()
    second = make_job()

    assert first.id != second.id


def test_job_rejects_invalid_category():
    with pytest.raises(ValueError, match="category"):
        make_job(category="invalid")


def test_job_rejects_invalid_mode():
    with pytest.raises(ValueError, match="mode"):
        make_job(mode="invalid")


def test_job_rejects_invalid_status():
    with pytest.raises(ValueError, match="status"):
        make_job(status="invalid")


def test_job_rejects_invalid_id():
    with pytest.raises(ValueError, match="id"):
        make_job(id="not-a-uuid")


# ---------------------------------------------------------------------------
# Timestamps
# ---------------------------------------------------------------------------


def test_new_job_has_equal_creation_and_update_timestamps():
    job = make_job()

    assert job.created_at == job.updated_at


def test_job_uses_created_at_when_updated_at_is_omitted():
    created = datetime.now(timezone.utc)

    job = make_job(created_at=created)

    assert job.created_at == created
    assert job.updated_at == created


def test_job_rejects_updated_at_before_created_at():
    created = datetime.now(timezone.utc)

    with pytest.raises(ValueError, match="updated_at"):
        make_job(
            created_at=created,
            updated_at=created - timedelta(seconds=1),
        )


def test_job_rejects_naive_created_at():
    with pytest.raises(ValueError, match="timezone-aware"):
        make_job(created_at=datetime.now())


def test_job_rejects_naive_updated_at():
    with pytest.raises(ValueError, match="timezone-aware"):
        make_job(
            updated_at=datetime.now(),
        )


# ---------------------------------------------------------------------------
# Item counts and progress
# ---------------------------------------------------------------------------


def test_job_rejects_negative_total_items():
    with pytest.raises(ValueError, match="total_items"):
        make_job(total_items=-1)


def test_job_rejects_negative_processed_items():
    with pytest.raises(ValueError, match="processed_items"):
        make_job(
            total_items=10,
            processed_items=-1,
        )


def test_job_rejects_processed_items_above_total():
    with pytest.raises(ValueError, match="exceed"):
        make_job(
            total_items=10,
            processed_items=11,
        )


@pytest.mark.parametrize(
    ("field_name", "value"),
    [
        ("total_items", True),
        ("total_items", 1.5),
        ("processed_items", False),
        ("processed_items", 1.5),
    ],
)
def test_job_rejects_invalid_item_count_types(field_name, value):
    with pytest.raises(ValueError):
        make_job(**{field_name: value})


def test_job_calculates_progress():
    job = make_job(
        total_items=200,
        processed_items=50,
    )

    assert job.progress == 25.0


def test_job_zero_items_has_zero_progress():
    job = make_job()

    assert job.progress == 0.0


# ---------------------------------------------------------------------------
# Job creation type and lineage
# ---------------------------------------------------------------------------


def test_initial_job_has_no_lineage():
    job = make_job()

    assert job.creation_type == JobCreationType.INITIAL
    assert job.parent_job_id is None
    assert job.source_job_id is None
    assert job.attempt_number == 1


def test_job_accepts_retry_lineage():
    parent_id = uuid4()
    source_id = uuid4()

    job = make_job(
        creation_type=JobCreationType.RETRY,
        parent_job_id=parent_id,
        source_job_id=source_id,
        attempt_number=2,
    )

    assert job.parent_job_id == parent_id
    assert job.source_job_id == source_id
    assert job.attempt_number == 2


def test_job_accepts_run_again_lineage():
    parent_id = uuid4()
    source_id = uuid4()

    job = make_job(
        creation_type=JobCreationType.RUN_AGAIN,
        parent_job_id=parent_id,
        source_job_id=source_id,
    )

    assert job.creation_type == JobCreationType.RUN_AGAIN
    assert job.attempt_number == 1


def test_job_accepts_edit_lineage():
    parent_id = uuid4()
    source_id = uuid4()

    job = make_job(
        creation_type=JobCreationType.EDIT,
        parent_job_id=parent_id,
        source_job_id=source_id,
    )

    assert job.creation_type == JobCreationType.EDIT
    assert job.attempt_number == 1


def test_job_rejects_invalid_creation_type():
    with pytest.raises(ValueError, match="creation_type"):
        make_job(creation_type="retry")


def test_job_rejects_invalid_attempt_number():
    with pytest.raises(ValueError, match="attempt_number"):
        make_job(attempt_number=0)


def test_job_rejects_boolean_attempt_number():
    with pytest.raises(ValueError, match="attempt_number"):
        make_job(attempt_number=True)


def test_initial_job_rejects_parent_job_id():
    with pytest.raises(ValueError, match="INITIAL"):
        make_job(parent_job_id=uuid4())


def test_initial_job_rejects_source_job_id():
    with pytest.raises(ValueError, match="INITIAL"):
        make_job(source_job_id=uuid4())


def test_initial_job_rejects_attempt_number_above_one():
    with pytest.raises(ValueError, match="INITIAL"):
        make_job(attempt_number=2)


def test_retry_requires_parent_job_id():
    with pytest.raises(ValueError, match="parent_job_id"):
        make_job(
            creation_type=JobCreationType.RETRY,
            source_job_id=uuid4(),
            attempt_number=2,
        )


def test_retry_requires_source_job_id():
    with pytest.raises(ValueError, match="source_job_id"):
        make_job(
            creation_type=JobCreationType.RETRY,
            parent_job_id=uuid4(),
            attempt_number=2,
        )


def test_retry_requires_attempt_number_at_least_two():
    with pytest.raises(ValueError, match="attempt_number"):
        make_job(
            creation_type=JobCreationType.RETRY,
            parent_job_id=uuid4(),
            source_job_id=uuid4(),
            attempt_number=1,
        )


@pytest.mark.parametrize(
    "creation_type",
    [
        JobCreationType.RUN_AGAIN,
        JobCreationType.EDIT,
    ],
)
def test_non_retry_derived_job_requires_attempt_number_one(
    creation_type,
):
    with pytest.raises(ValueError, match="attempt_number"):
        make_job(
            creation_type=creation_type,
            parent_job_id=uuid4(),
            source_job_id=uuid4(),
            attempt_number=2,
        )


@pytest.mark.parametrize(
    "creation_type",
    [
        JobCreationType.RETRY,
        JobCreationType.RUN_AGAIN,
        JobCreationType.EDIT,
    ],
)
def test_derived_job_requires_parent_and_source(
    creation_type,
):
    with pytest.raises(ValueError):
        make_job(creation_type=creation_type)


def test_job_rejects_non_uuid_parent_job_id():
    with pytest.raises(ValueError, match="parent_job_id"):
        make_job(
            creation_type=JobCreationType.EDIT,
            parent_job_id="invalid",
            source_job_id=uuid4(),
        )


def test_job_rejects_non_uuid_source_job_id():
    with pytest.raises(ValueError, match="source_job_id"):
        make_job(
            creation_type=JobCreationType.EDIT,
            parent_job_id=uuid4(),
            source_job_id="invalid",
        )


def test_job_cannot_reference_itself_as_parent():
    job_id = uuid4()

    with pytest.raises(ValueError, match="itself"):
        make_job(
            id=job_id,
            creation_type=JobCreationType.EDIT,
            parent_job_id=job_id,
            source_job_id=uuid4(),
        )


def test_job_cannot_reference_itself_as_source():
    job_id = uuid4()

    with pytest.raises(ValueError, match="itself"):
        make_job(
            id=job_id,
            creation_type=JobCreationType.EDIT,
            parent_job_id=uuid4(),
            source_job_id=job_id,
        )


# ---------------------------------------------------------------------------
# Serialization
# ---------------------------------------------------------------------------


def test_job_serializes_to_json_compatible_dict():
    job = make_job(
        category=JobCategory.RENT,
        mode=JobMode.CLOUD,
        total_items=100,
        processed_items=40,
    )

    data = job.to_dict()

    assert data["id"] == str(job.id)
    assert data["category"] == "rent"
    assert data["mode"] == "cloud"
    assert data["status"] == "queued"
    assert data["total_items"] == 100
    assert data["processed_items"] == 40
    assert data["progress"] == 40.0
    assert data["creation_type"] == "initial"
    assert data["parent_job_id"] is None
    assert data["source_job_id"] is None
    assert data["attempt_number"] == 1
    assert isinstance(data["created_at"], str)
    assert isinstance(data["updated_at"], str)


def test_job_serializes_lineage_fields():
    parent_id = uuid4()
    source_id = uuid4()

    job = make_job(
        creation_type=JobCreationType.RETRY,
        parent_job_id=parent_id,
        source_job_id=source_id,
        attempt_number=2,
    )

    data = job.to_dict()

    assert data["creation_type"] == "retry"
    assert data["parent_job_id"] == str(parent_id)
    assert data["source_job_id"] == str(source_id)
    assert data["attempt_number"] == 2


# ---------------------------------------------------------------------------
# Status transitions
# ---------------------------------------------------------------------------


def test_job_can_transition_from_queued_to_preparing():
    job = make_job()

    job.transition_to(JobStatus.PREPARING)

    assert job.status == JobStatus.PREPARING


def test_job_can_transition_to_running():
    job = make_job()

    job.transition_to(JobStatus.PREPARING)
    job.transition_to(JobStatus.RUNNING)

    assert job.status == JobStatus.RUNNING


def test_job_rejects_invalid_status_transition():
    job = make_job()

    with pytest.raises(ValueError, match="Invalid job status transition"):
        job.transition_to(JobStatus.COMPLETED)


def test_completed_job_cannot_be_restarted():
    job = make_job()
    job.transition_to(JobStatus.PREPARING)
    job.transition_to(JobStatus.RUNNING)
    job.transition_to(JobStatus.COMPLETED)

    with pytest.raises(ValueError, match="Invalid job status transition"):
        job.transition_to(JobStatus.RUNNING)


def test_failed_job_is_terminal():
    job = make_job()
    job.transition_to(JobStatus.PREPARING)
    job.transition_to(JobStatus.FAILED)

    with pytest.raises(ValueError, match="Invalid job status transition"):
        job.transition_to(JobStatus.RUNNING)


# ---------------------------------------------------------------------------
# Progress updates
# ---------------------------------------------------------------------------


def test_progress_can_only_be_updated_while_running():
    job = make_job(total_items=100)

    with pytest.raises(ValueError, match="only be updated while running"):
        job.update_progress(10)


def test_progress_updates_processed_items():
    job = make_job(total_items=100)
    job.transition_to(JobStatus.PREPARING)
    job.transition_to(JobStatus.RUNNING)

    job.update_progress(35)

    assert job.processed_items == 35
    assert job.progress == 35.0


def test_progress_cannot_decrease():
    job = make_job(
        total_items=100,
        processed_items=40,
    )
    job.transition_to(JobStatus.PREPARING)
    job.transition_to(JobStatus.RUNNING)

    with pytest.raises(ValueError, match="cannot decrease"):
        job.update_progress(20)


def test_progress_cannot_exceed_total():
    job = make_job(total_items=100)
    job.transition_to(JobStatus.PREPARING)
    job.transition_to(JobStatus.RUNNING)

    with pytest.raises(ValueError, match="cannot exceed"):
        job.update_progress(101)


def test_progress_rejects_non_integer_values():
    job = make_job(total_items=100)
    job.transition_to(JobStatus.PREPARING)
    job.transition_to(JobStatus.RUNNING)

    with pytest.raises(ValueError, match="must be an integer"):
        job.update_progress(10.5)


def test_progress_rejects_boolean_values():
    job = make_job(total_items=100)
    job.transition_to(JobStatus.PREPARING)
    job.transition_to(JobStatus.RUNNING)

    with pytest.raises(ValueError, match="must be an integer"):
        job.update_progress(True)


def test_progress_update_refreshes_timestamp():
    job = make_job(total_items=100)
    job.transition_to(JobStatus.PREPARING)
    job.transition_to(JobStatus.RUNNING)

    previous_timestamp = job.updated_at
    job.update_progress(10)

    assert job.updated_at > previous_timestamp


# ---------------------------------------------------------------------------
# Cancellation
# ---------------------------------------------------------------------------


def test_cancellation_request_does_not_cancel_job_immediately():
    job = make_job()
    job.transition_to(JobStatus.PREPARING)
    job.transition_to(JobStatus.RUNNING)

    job.request_cancellation()

    assert job.cancellation_requested is True
    assert job.status == JobStatus.RUNNING


def test_cancellation_can_be_acknowledged():
    job = make_job()
    job.transition_to(JobStatus.PREPARING)
    job.transition_to(JobStatus.RUNNING)

    job.request_cancellation()
    job.acknowledge_cancellation()

    assert job.status == JobStatus.CANCELLED
    assert job.cancellation_requested is True


def test_cancellation_cannot_be_acknowledged_without_request():
    job = make_job()

    with pytest.raises(ValueError, match="No cancellation request"):
        job.acknowledge_cancellation()


def test_cancellation_request_is_idempotent():
    job = make_job()

    job.request_cancellation()
    first_timestamp = job.updated_at

    job.request_cancellation()

    assert job.cancellation_requested is True
    assert job.updated_at == first_timestamp


def test_terminal_job_rejects_cancellation_request():
    job = make_job()
    job.transition_to(JobStatus.PREPARING)
    job.transition_to(JobStatus.RUNNING)
    job.transition_to(JobStatus.COMPLETED)

    with pytest.raises(ValueError, match="terminal job"):
        job.request_cancellation()


def test_job_serializes_cancellation_request():
    job = make_job(category=JobCategory.RENT)
    job.request_cancellation()

    data = job.to_dict()

    assert data["cancellation_requested"] is True
    assert data["status"] == "queued"

# ---------------------------------------------------------------------------
# Contract hardening
# ---------------------------------------------------------------------------


def test_allowed_transitions_mapping_is_immutable():
    from engine.contracts.job import ALLOWED_TRANSITIONS

    with pytest.raises(TypeError):
        ALLOWED_TRANSITIONS[JobStatus.QUEUED] = frozenset()


def test_allowed_transition_sets_are_immutable():
    from engine.contracts.job import ALLOWED_TRANSITIONS

    with pytest.raises(AttributeError):
        ALLOWED_TRANSITIONS[JobStatus.QUEUED].add(
            JobStatus.COMPLETED
        )


def test_cancelled_job_requires_cancellation_request():
    with pytest.raises(
        ValueError,
        match="CANCELLED jobs must have cancellation_requested=True",
    ):
        make_job(status=JobStatus.CANCELLED)


def test_cancelled_job_accepts_cancellation_request():
    job = make_job(
        status=JobStatus.CANCELLED,
        cancellation_requested=True,
    )

    assert job.status == JobStatus.CANCELLED
    assert job.cancellation_requested is True


def test_transition_rejects_corrupted_current_status():
    job = make_job()

    job.status = "invalid"

    with pytest.raises(ValueError, match="status"):
        job.transition_to(JobStatus.PREPARING)

# ---------------------------------------------------------------------------
# Failure reason
# ---------------------------------------------------------------------------

def test_failed_job_accepts_failure_reason():
    job = make_job(
        status=JobStatus.FAILED,
        failure_reason="interrupted_by_restart",
    )

    assert job.failure_reason == "interrupted_by_restart"


def test_failed_job_accepts_missing_failure_reason():
    job = make_job(status=JobStatus.FAILED)

    assert job.failure_reason is None


@pytest.mark.parametrize("failure_reason", ["", "   ", "\t\n"])
def test_job_rejects_empty_failure_reason(failure_reason):
    with pytest.raises(ValueError, match="empty or whitespace"):
        make_job(
            status=JobStatus.FAILED,
            failure_reason=failure_reason,
        )


def test_job_rejects_non_string_failure_reason():
    with pytest.raises(ValueError, match="string or None"):
        make_job(
            status=JobStatus.FAILED,
            failure_reason=123,
        )


def test_non_failed_job_rejects_failure_reason():
    with pytest.raises(ValueError, match="only allowed for FAILED"):
        make_job(
            status=JobStatus.QUEUED,
            failure_reason="interrupted_by_restart",
        )


def test_failure_transition_records_reason_and_clears_cancellation():
    job = make_job()
    job.transition_to(JobStatus.PREPARING)
    job.transition_to(JobStatus.RUNNING)
    job.request_cancellation()

    previous_timestamp = job.updated_at

    job.transition_to(
        JobStatus.FAILED,
        failure_reason="interrupted_by_restart",
    )

    assert job.status == JobStatus.FAILED
    assert job.failure_reason == "interrupted_by_restart"
    assert job.cancellation_requested is False
    assert job.updated_at > previous_timestamp


def test_failure_transition_accepts_no_reason():
    job = make_job()
    job.transition_to(JobStatus.PREPARING)

    job.transition_to(JobStatus.FAILED)

    assert job.status == JobStatus.FAILED
    assert job.failure_reason is None


def test_non_failure_transition_rejects_failure_reason():
    job = make_job()

    with pytest.raises(ValueError, match="only be supplied"):
        job.transition_to(
            JobStatus.PREPARING,
            failure_reason="interrupted_by_restart",
        )