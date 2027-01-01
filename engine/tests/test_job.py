"""Tests for the shared job contract."""

from datetime import datetime, timedelta, timezone
from uuid import UUID

import pytest

from engine.contracts import Job, JobCategory, JobMode, JobStatus


def test_job_uses_expected_defaults():
    job = Job(category=JobCategory.SALE)

    assert isinstance(job.id, UUID)
    assert job.status == JobStatus.QUEUED
    assert job.mode == JobMode.LOCAL
    assert job.total_items == 0
    assert job.processed_items == 0
    assert job.progress == 0.0


def test_job_accepts_all_categories():
    for category in JobCategory:
        job = Job(category=category)
        assert job.category == category


def test_job_accepts_cloud_mode():
    job = Job(
        category=JobCategory.RENT,
        mode=JobMode.CLOUD,
    )

    assert job.mode == JobMode.CLOUD


def test_job_rejects_invalid_category():
    with pytest.raises(ValueError, match="category"):
        Job(category="invalid")


def test_job_rejects_invalid_mode():
    with pytest.raises(ValueError, match="mode"):
        Job(category=JobCategory.SALE, mode="invalid")


def test_job_rejects_invalid_status():
    with pytest.raises(ValueError, match="status"):
        Job(category=JobCategory.SALE, status="invalid")


def test_job_rejects_negative_total_items():
    with pytest.raises(ValueError, match="total_items"):
        Job(category=JobCategory.SALE, total_items=-1)


def test_job_rejects_negative_processed_items():
    with pytest.raises(ValueError, match="processed_items"):
        Job(
            category=JobCategory.SALE,
            total_items=10,
            processed_items=-1,
        )


def test_job_rejects_processed_items_above_total():
    with pytest.raises(ValueError, match="exceed"):
        Job(
            category=JobCategory.SALE,
            total_items=10,
            processed_items=11,
        )


def test_job_calculates_progress():
    job = Job(
        category=JobCategory.SALE,
        total_items=200,
        processed_items=50,
    )

    assert job.progress == 25.0


def test_job_zero_items_has_zero_progress():
    job = Job(category=JobCategory.SALE)

    assert job.progress == 0.0


def test_job_rejects_updated_at_before_created_at():
    created = datetime.now(timezone.utc)

    with pytest.raises(ValueError, match="updated_at"):
        Job(
            category=JobCategory.SALE,
            created_at=created,
            updated_at=created - timedelta(seconds=1),
        )


def test_job_serializes_to_json_compatible_dict():
    job = Job(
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
    assert isinstance(data["created_at"], str)
    assert isinstance(data["updated_at"], str)


def test_each_job_receives_a_unique_id():
    first = Job(category=JobCategory.SALE)
    second = Job(category=JobCategory.SALE)

    assert first.id != second.id


def test_job_can_transition_from_queued_to_preparing():
    job = Job(category=JobCategory.SALE)

    job.transition_to(JobStatus.PREPARING)

    assert job.status == JobStatus.PREPARING


def test_job_can_transition_to_running():
    job = Job(category=JobCategory.SALE)

    job.transition_to(JobStatus.PREPARING)
    job.transition_to(JobStatus.RUNNING)

    assert job.status == JobStatus.RUNNING


def test_job_rejects_invalid_status_transition():
    job = Job(category=JobCategory.SALE)

    with pytest.raises(ValueError, match="Invalid job status transition"):
        job.transition_to(JobStatus.COMPLETED)


def test_completed_job_cannot_be_restarted():
    job = Job(category=JobCategory.SALE)
    job.transition_to(JobStatus.PREPARING)
    job.transition_to(JobStatus.RUNNING)
    job.transition_to(JobStatus.COMPLETED)

    with pytest.raises(ValueError, match="Invalid job status transition"):
        job.transition_to(JobStatus.RUNNING)


def test_failed_job_is_terminal():
    job = Job(category=JobCategory.SALE)
    job.transition_to(JobStatus.PREPARING)
    job.transition_to(JobStatus.FAILED)

    with pytest.raises(ValueError, match="Invalid job status transition"):
        job.transition_to(JobStatus.RUNNING)


def test_progress_can_only_be_updated_while_running():
    job = Job(
        category=JobCategory.SALE,
        total_items=100,
    )

    with pytest.raises(ValueError, match="only be updated while running"):
        job.update_progress(10)


def test_progress_updates_processed_items():
    job = Job(
        category=JobCategory.SALE,
        total_items=100,
    )
    job.transition_to(JobStatus.PREPARING)
    job.transition_to(JobStatus.RUNNING)

    job.update_progress(35)

    assert job.processed_items == 35
    assert job.progress == 35.0


def test_progress_cannot_decrease():
    job = Job(
        category=JobCategory.SALE,
        total_items=100,
        processed_items=40,
    )
    job.transition_to(JobStatus.PREPARING)
    job.transition_to(JobStatus.RUNNING)

    with pytest.raises(ValueError, match="cannot decrease"):
        job.update_progress(20)


def test_progress_cannot_exceed_total():
    job = Job(
        category=JobCategory.SALE,
        total_items=100,
    )
    job.transition_to(JobStatus.PREPARING)
    job.transition_to(JobStatus.RUNNING)

    with pytest.raises(ValueError, match="cannot exceed"):
        job.update_progress(101)


def test_progress_rejects_non_integer_values():
    job = Job(
        category=JobCategory.SALE,
        total_items=100,
    )
    job.transition_to(JobStatus.PREPARING)
    job.transition_to(JobStatus.RUNNING)

    with pytest.raises(ValueError, match="must be an integer"):
        job.update_progress(10.5)


def test_progress_update_refreshes_timestamp():
    job = Job(
        category=JobCategory.SALE,
        total_items=100,
    )
    job.transition_to(JobStatus.PREPARING)
    job.transition_to(JobStatus.RUNNING)

    previous_timestamp = job.updated_at
    job.update_progress(10)

    assert job.updated_at > previous_timestamp


def test_cancellation_request_does_not_cancel_job_immediately():
    job = Job(category=JobCategory.SALE)
    job.transition_to(JobStatus.PREPARING)
    job.transition_to(JobStatus.RUNNING)

    job.request_cancellation()

    assert job.cancellation_requested is True
    assert job.status == JobStatus.RUNNING


def test_cancellation_can_be_acknowledged():
    job = Job(category=JobCategory.SALE)
    job.transition_to(JobStatus.PREPARING)
    job.transition_to(JobStatus.RUNNING)

    job.request_cancellation()
    job.acknowledge_cancellation()

    assert job.status == JobStatus.CANCELLED
    assert job.cancellation_requested is True


def test_cancellation_cannot_be_acknowledged_without_request():
    job = Job(category=JobCategory.SALE)

    with pytest.raises(ValueError, match="No cancellation request"):
        job.acknowledge_cancellation()


def test_cancellation_request_is_idempotent():
    job = Job(category=JobCategory.SALE)

    job.request_cancellation()
    first_timestamp = job.updated_at

    job.request_cancellation()

    assert job.cancellation_requested is True
    assert job.updated_at == first_timestamp


def test_terminal_job_rejects_cancellation_request():
    job = Job(category=JobCategory.SALE)
    job.transition_to(JobStatus.PREPARING)
    job.transition_to(JobStatus.RUNNING)
    job.transition_to(JobStatus.COMPLETED)

    with pytest.raises(ValueError, match="terminal job"):
        job.request_cancellation()


def test_job_serializes_cancellation_request():
    job = Job(category=JobCategory.RENT)
    job.request_cancellation()

    data = job.to_dict()

    assert data["cancellation_requested"] is True
    assert data["status"] == "queued"
