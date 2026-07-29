"""Domain models representing execution traces and states for visualization."""

from dataclasses import dataclass, field
from typing import Any


@dataclass(frozen=True)
class ExecutionStep:
    """Represents a single step in the execution of an algorithm.

    Attributes:
        line_number: The line number of the code being executed.
        event_type: The type of event (e.g., 'line', 'call', 'return').
        local_variables: A snapshot of the local variables at this step.
        step_index: The sequential index of this step in the execution trace.
        timestamp: The relative or absolute time offset of this step.
    """

    line_number: int
    event_type: str
    local_variables: dict[str, Any] = field(default_factory=dict)
    step_index: int = 0
    timestamp: float = 0.0


@dataclass(frozen=True)
class ExecutionTrace:
    """Represents a recorded trace of an algorithm's execution.

    Attributes:
        steps: The ordered list of execution steps.
        metadata: Target function metadata (e.g., function name, argument list).
    """

    steps: list[ExecutionStep]
    metadata: dict[str, Any] = field(default_factory=dict)


@dataclass(frozen=True)
class VisualizationFrame:
    """Represents the renderable state derived from one or more execution steps.

    Attributes:
        state: The visual state properties (e.g., pointer positions, highlighted elements).
        step_index: The index of the execution step from which this frame is derived.
    """

    state: dict[str, Any]
    step_index: int
