"""Domain models representing execution traces and states for visualization."""

import copy
from collections.abc import Mapping, Sequence
from dataclasses import dataclass, field
from enum import StrEnum
from types import MappingProxyType
from typing import Any


def _snapshot(values: Mapping[str, Any]) -> Mapping[str, Any]:
    """Return a deep, read-only copy of a variable mapping.

    Tracers hand over live frame state: ``sys.settrace`` reuses the same mapping
    across callbacks, and its values reference the very containers the algorithm
    mutates. Recording those references makes every step display the final state,
    so the snapshot is taken here rather than left to each tracer.

    Values that cannot be deep-copied (open files, sockets, locks) are kept by
    reference, since dropping the variable entirely would be a worse lie than
    showing a shared one.
    """
    snapshot: dict[str, Any] = {}
    for name, value in values.items():
        try:
            snapshot[name] = copy.deepcopy(value)
        except Exception:
            # An uncopyable local must not abort the trace it appears in
            snapshot[name] = value
    return MappingProxyType(snapshot)


class EventType(StrEnum):
    """The kind of interpreter event a step was recorded for."""

    CALL = "call"
    LINE = "line"
    RETURN = "return"
    EXCEPTION = "exception"


@dataclass(frozen=True)
class ExecutionStep:
    """Represents a single step in the execution of an algorithm.

    Attributes:
        line_number: The 1-based line number of the code being executed.
        event_type: The kind of event. Raw strings are accepted at the boundary
            and coerced to EventType; unknown values raise ValueError.
        local_variables: A deep, read-only snapshot of the local variables at this
            step, decoupled from the live frame it was captured from.
        step_index: The 0-based position of this step in its execution trace.
        timestamp: The relative or absolute time offset of this step.
    """

    line_number: int
    event_type: EventType | str
    step_index: int
    local_variables: Mapping[str, Any] = field(default_factory=dict)
    timestamp: float = 0.0

    def __post_init__(self) -> None:
        """Coerce the event type, snapshot the locals and reject invalid values."""
        object.__setattr__(self, "event_type", EventType(self.event_type))
        object.__setattr__(self, "local_variables", _snapshot(self.local_variables))
        if self.line_number < 1:
            raise ValueError("line_number must be positive")
        if self.step_index < 0:
            raise ValueError("step_index cannot be negative")
        if self.timestamp < 0:
            raise ValueError("timestamp cannot be negative")


@dataclass(frozen=True)
class ExecutionTrace:
    """Represents a recorded trace of an algorithm's execution.

    Attributes:
        steps: The ordered execution steps. Each step's ``step_index`` must match
            its position, so consumers can index into the trace by either.
        metadata: Target function metadata (e.g., function name, argument list).
    """

    steps: Sequence[ExecutionStep]
    metadata: Mapping[str, Any] = field(default_factory=dict)

    def __post_init__(self) -> None:
        """Freeze the containers and verify that positions and indices agree."""
        object.__setattr__(self, "steps", tuple(self.steps))
        object.__setattr__(self, "metadata", MappingProxyType(dict(self.metadata)))
        for position, step in enumerate(self.steps):
            if step.step_index != position:
                raise ValueError(f"step at position {position} claims step_index {step.step_index}")


@dataclass(frozen=True)
class VisualizationFrame:
    """Represents the renderable state derived from one or more execution steps.

    Attributes:
        state: The visual state properties (e.g., pointer positions, highlighted
            elements), stored as a read-only mapping.
        step_index: The index of the execution step from which this frame is derived.
    """

    state: Mapping[str, Any]
    step_index: int

    def __post_init__(self) -> None:
        """Freeze the state mapping and reject a negative step index."""
        object.__setattr__(self, "state", MappingProxyType(dict(self.state)))
        if self.step_index < 0:
            raise ValueError("step_index cannot be negative")
