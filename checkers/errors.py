"""Exceptions used when test-owned data cannot be cleaned up."""


class CleanupError(RuntimeError):
    """One or more test-owned records could not be removed."""
