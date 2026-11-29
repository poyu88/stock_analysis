"""Structured domain errors for data-contract validation."""

from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(eq=False)
class DomainError(Exception):
    """Validation or contract failure with structured fields.

    Attributes:
        code: Stable machine-readable code (minimal taxonomy for T02).
        message: Human-readable explanation.
        affected: Field or entity names involved.
        retryable: Whether a caller may retry the same input unchanged.
    """

    code: str
    message: str
    affected: tuple[str, ...] = field(default_factory=tuple)
    retryable: bool = False

    def __post_init__(self) -> None:
        """Ensure Exception args carry the message for ``str(error)``."""
        Exception.__init__(self, self.message)
