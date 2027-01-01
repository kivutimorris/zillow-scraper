"""Application service for creating and managing jobs.

This service is intentionally in-memory only.
It does not implement persistence, scheduling, or execution.
"""

from engine.contracts.job import (
    Job,
    JobCategory,
    JobCreationType,
    JobMode,
    JobStatus,
)
from engine.contracts.job_management import (
    InvalidJobLineageError,
    InvalidJobOperationError,
    JobConfigurationSnapshot,
    ManagedJob,
)


class JobManagementService:
    """Create new jobs while preserving execution history and lineage."""

    @staticmethod
    def _validate_managed_job(value: ManagedJob, name: str) -> None:
        if not isinstance(value, ManagedJob):
            raise InvalidJobOperationError(
                f"{name} must be a ManagedJob"
            )

        # ManagedJob is frozen, but its Job is intentionally mutable.
        # Revalidate it at every service boundary before trusting its state.
        try:
            value.job.validate()
        except ValueError as exc:
            raise InvalidJobOperationError(
                f"{name} contains an invalid Job: {exc}"
            ) from exc

    @staticmethod
    def _validate_configuration(
        configuration: JobConfigurationSnapshot,
    ) -> None:
        if not isinstance(configuration, JobConfigurationSnapshot):
            raise InvalidJobOperationError(
                "configuration must be a JobConfigurationSnapshot"
            )

    def _validate_lineage(
        self,
        *,
        parent: ManagedJob,
        source: ManagedJob,
    ) -> None:
        """Verify that source is the actual initial root of parent."""

        self._validate_managed_job(parent, "parent")
        self._validate_managed_job(source, "source")

        parent_job = parent.job
        source_job = source.job

        if source_job.creation_type != JobCreationType.INITIAL:
            raise InvalidJobLineageError(
                "source must be an INITIAL job"
            )

        if (
            source_job.parent_job_id is not None
            or source_job.source_job_id is not None
            or source_job.attempt_number != 1
        ):
            raise InvalidJobLineageError(
                "source must be a root job without parent or source references"
            )

        if (
            parent_job.category != source_job.category
            or parent_job.mode != source_job.mode
        ):
            raise InvalidJobLineageError(
                "parent and source must have the same category and mode"
            )

        if parent_job.creation_type == JobCreationType.INITIAL:
            if parent_job.id != source_job.id:
                raise InvalidJobLineageError(
                    "An INITIAL parent must itself be the source job"
                )
            return

        if parent_job.source_job_id != source_job.id:
            raise InvalidJobLineageError(
                "source is not the root of the parent job"
            )

        if parent_job.parent_job_id is None:
            raise InvalidJobLineageError(
                "A derived parent must reference its immediate parent"
            )

    @staticmethod
    def _create_derived_job(
        *,
        parent: ManagedJob,
        source: ManagedJob,
        creation_type: JobCreationType,
        configuration: JobConfigurationSnapshot,
        attempt_number: int = 1,
    ) -> ManagedJob:
        """Construct a new queued job without modifying existing jobs."""

        job = Job(
            category=parent.job.category,
            mode=parent.job.mode,
            status=JobStatus.QUEUED,
            creation_type=creation_type,
            parent_job_id=parent.job.id,
            source_job_id=source.job.id,
            attempt_number=attempt_number,
        )

        return ManagedJob(
            job=job,
            configuration=configuration,
        )

    def create_initial_job(
        self,
        *,
        category: JobCategory,
        mode: JobMode,
        configuration: JobConfigurationSnapshot,
    ) -> ManagedJob:
        """Create a new initial execution."""

        if not isinstance(category, JobCategory):
            raise InvalidJobOperationError(
                "category must be a JobCategory"
            )

        if not isinstance(mode, JobMode):
            raise InvalidJobOperationError(
                "mode must be a JobMode"
            )

        self._validate_configuration(configuration)

        job = Job(
            category=category,
            mode=mode,
            status=JobStatus.QUEUED,
            creation_type=JobCreationType.INITIAL,
            attempt_number=1,
        )

        return ManagedJob(
            job=job,
            configuration=configuration,
        )

    def retry_job(
        self,
        *,
        parent: ManagedJob,
        source: ManagedJob,
    ) -> ManagedJob:
        """Create a new retry of a failed execution."""

        self._validate_lineage(
            parent=parent,
            source=source,
        )

        if parent.job.status != JobStatus.FAILED:
            raise InvalidJobOperationError(
                "Only FAILED jobs can be retried"
            )

        return self._create_derived_job(
            parent=parent,
            source=source,
            creation_type=JobCreationType.RETRY,
            configuration=parent.configuration,
            attempt_number=parent.job.attempt_number + 1,
        )

    def run_again(
        self,
        *,
        parent: ManagedJob,
        source: ManagedJob,
    ) -> ManagedJob:
        """Create a new execution from a completed or cancelled job."""

        self._validate_lineage(
            parent=parent,
            source=source,
        )

        if parent.job.status not in {
            JobStatus.COMPLETED,
            JobStatus.CANCELLED,
        }:
            raise InvalidJobOperationError(
                "Only COMPLETED or CANCELLED jobs can be run again"
            )

        return self._create_derived_job(
            parent=parent,
            source=source,
            creation_type=JobCreationType.RUN_AGAIN,
            configuration=parent.configuration,
            attempt_number=1,
        )

    def create_edited_job(
        self,
        *,
        parent: ManagedJob,
        source: ManagedJob,
        configuration: JobConfigurationSnapshot,
    ) -> ManagedJob:
        """Create a new execution using an edited configuration."""

        self._validate_lineage(
            parent=parent,
            source=source,
        )
        self._validate_configuration(configuration)

        if parent.job.status in {
            JobStatus.PREPARING,
            JobStatus.RUNNING,
            JobStatus.PAUSED,
        }:
            raise InvalidJobOperationError(
                "Active jobs cannot be edited"
            )

        return self._create_derived_job(
            parent=parent,
            source=source,
            creation_type=JobCreationType.EDIT,
            configuration=configuration,
            attempt_number=1,
        )
