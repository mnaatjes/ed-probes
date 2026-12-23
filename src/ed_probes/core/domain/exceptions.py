"""Domain exceptions for ed-probes."""


class DomainError(Exception):
    """Base exception for all domain-level errors."""


class ProbeConfigError(DomainError, ValueError):
    """Raised when a probe or boundary wrapper is misconfigured."""


DomainValidationError = ProbeConfigError
