"""Contracts for job management and immutable configuration snapshots."""

import json
from dataclasses import dataclass
from typing import Any, Mapping

from engine.contracts.job import Job


class JobManagementError(Exception):
    """Base exception for job management errors."""


class InvalidJobOperationError(JobManagementError):
    """Raised when an operation is not allowed for a job's state."""


class InvalidJobLineageError(InvalidJobOperationError):
    """Raised when parent and source jobs do not form valid lineage."""


def _reject_non_standard_json_constant(value: str) -> None:
    """Reject NaN and Infinity values accepted by Python's JSON parser."""
    raise ValueError(f"Non-standard JSON constant: {value}")


def _validate_string_mapping_keys(value: Any) -> None:
    """Require string keys in all mappings, including nested mappings."""
    if isinstance(value, Mapping):
        for key, nested_value in value.items():
            if not isinstance(key, str):
                raise ValueError(
                    "configuration mapping keys must be strings"
                )
            _validate_string_mapping_keys(nested_value)

    elif isinstance(value, (list, tuple)):
        for nested_value in value:
            _validate_string_mapping_keys(nested_value)


@dataclass(frozen=True, slots=True)
class JobConfigurationSnapshot:
    """Immutable, versioned JSON configuration captured for an execution.

    The JSON payload is stored as a string rather than a mutable dictionary.
    Calling to_mapping() returns a fresh dictionary.
    """

    schema_version: str
    payload: str

    def __post_init__(self) -> None:
        if not isinstance(self.schema_version, str) or not self.schema_version.strip():
            raise ValueError("schema_version must be a non-empty string")

        if not isinstance(self.payload, str):
            raise ValueError("payload must be a JSON string")

        try:
            configuration = json.loads(
                self.payload,
                parse_constant=_reject_non_standard_json_constant,
            )
        except (TypeError, ValueError) as exc:
            raise ValueError("payload must contain valid JSON") from exc

        if not isinstance(configuration, dict):
            raise ValueError("configuration payload must be a JSON object")

    @classmethod
    def from_mapping(
        cls,
        schema_version: str,
        configuration: Mapping[str, Any],
    ) -> "JobConfigurationSnapshot":
        """Create a snapshot from a mapping using deterministic JSON."""

        if not isinstance(configuration, Mapping):
            raise ValueError("configuration must be a mapping")

        _validate_string_mapping_keys(configuration)

        try:
            payload = json.dumps(
                dict(configuration),
                sort_keys=True,
                separators=(",", ":"),
                allow_nan=False,
            )
        except (TypeError, ValueError) as exc:
            raise ValueError(
                "configuration must contain JSON-compatible values"
            ) from exc

        return cls(
            schema_version=schema_version,
            payload=payload,
        )

    def to_mapping(self) -> dict[str, Any]:
        """Return a fresh mutable copy of the configuration."""
        return json.loads(self.payload)


@dataclass(frozen=True, slots=True)
class ManagedJob:
    """Associate an execution record with its configuration snapshot.

    The association is immutable. The Job itself remains mutable because its
    execution status and progress change during its lifecycle.
    """

    job: Job
    configuration: JobConfigurationSnapshot

    def __post_init__(self) -> None:
        if not isinstance(self.job, Job):
            raise ValueError("job must be a Job instance")

        if not isinstance(self.configuration, JobConfigurationSnapshot):
            raise ValueError(
                "configuration must be a JobConfigurationSnapshot"
            )
