"""Error contracts for the in-memory job queue."""

class JobQueueError(Exception):
    """Base exception for job queue operations."""

class InvalidManagedJobError(JobQueueError):
    """Raised when an enqueue receives an invalid ManagedJob."""

class JobNotQueuedError(JobQueueError):
    """Raised when an enqueue receives a job that is not QUEUED."""

class DuplicateJobIdError(JobQueueError):
    """Raised when a job UUID is already present in the queue."""

class JobNotFoundError(JobQueueError):
    """Raised when a requested job UUID is not present in the queue."""

class InvalidQueuePositionError(JobQueueError):
    """Raised when a requested queue position is invalid."""