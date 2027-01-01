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