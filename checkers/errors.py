"""Exceptions for response mismatches and test data cleanup."""


class CleanupError(RuntimeError):
    """One or more test-owned records could not be removed."""


class ProductOrderMismatchError(Exception):
    """The catalog page matches all expectations except the order of its products."""
