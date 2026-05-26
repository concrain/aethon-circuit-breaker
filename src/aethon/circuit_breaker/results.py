"""Result types for guarded_mutation (ADR-056).

Skipped means the precondition failed — state already moved past the
expected precondition (another actor completed the work). Not an error.

Mutated means the mutation succeeded and postcondition verified.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Any, Union


@dataclass(frozen=True, slots=True)
class Skipped:
    """Precondition failed — mutation was not attempted."""

    state: Any
    context: str


@dataclass(frozen=True, slots=True)
class Mutated:
    """Mutation succeeded and postcondition verified."""

    attempts: int
    context: str


GuardedResult = Union[Skipped, Mutated]
