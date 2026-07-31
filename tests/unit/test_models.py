"""Unit tests for algorithm visualizer domain models."""

from dataclasses import FrozenInstanceError

import pytest

from algorithm_visualizer.models.domain import (
    EventType,
    ExecutionStep,
    ExecutionTrace,
    VisualizationFrame,
)


def test_execution_step_creation() -> None:
    """Test that ExecutionStep is initialized with correct values and defaults."""
    step = ExecutionStep(
        line_number=42,
        event_type=EventType.LINE,
        step_index=1,
        local_variables={"x": 10},
        timestamp=0.1,
    )
    assert step.line_number == 42
    assert step.event_type == EventType.LINE
    assert step.local_variables == {"x": 10}
    assert step.step_index == 1
    assert step.timestamp == 0.1


def test_execution_step_defaults() -> None:
    """Test that ExecutionStep defaults are set correctly."""
    step = ExecutionStep(line_number=10, event_type=EventType.CALL, step_index=0)
    assert step.local_variables == {}
    assert step.timestamp == 0.0


def test_event_type_values() -> None:
    """Test the exact string values of the StrEnum members."""
    assert EventType.CALL.value == "call"
    assert EventType.LINE.value == "line"
    assert EventType.RETURN.value == "return"
    assert EventType.EXCEPTION.value == "exception"


def test_event_type_coercion_from_string() -> None:
    """Test that a raw event string is coerced and an unknown one is rejected."""
    step = ExecutionStep(line_number=1, event_type="line", step_index=0)
    assert isinstance(step.event_type, EventType)
    assert step.event_type == EventType.LINE

    with pytest.raises(ValueError, match="retrun"):
        ExecutionStep(line_number=1, event_type="retrun", step_index=0)


def test_execution_step_rejects_invalid_values() -> None:
    """Test that nonsense field values raise ValueError."""
    # Line numbers are 1-based
    for line_number in (-1, 0):
        with pytest.raises(ValueError, match="line_number must be positive"):
            ExecutionStep(line_number=line_number, event_type=EventType.LINE, step_index=0)

    with pytest.raises(ValueError, match="step_index cannot be negative"):
        ExecutionStep(line_number=1, event_type=EventType.LINE, step_index=-1)

    with pytest.raises(ValueError, match="timestamp cannot be negative"):
        ExecutionStep(line_number=1, event_type=EventType.LINE, step_index=0, timestamp=-0.1)


def test_locals_are_snapshotted_from_a_mutating_frame() -> None:
    """Test that steps captured from one reused mapping do not alias each other."""
    # Mimics a tracer callback handed the same live f_locals on every event
    frame_locals: dict[str, object] = {"i": 0}

    step0 = ExecutionStep(
        line_number=1, event_type=EventType.LINE, step_index=0, local_variables=frame_locals
    )
    frame_locals["i"] = 1
    step1 = ExecutionStep(
        line_number=1, event_type=EventType.LINE, step_index=1, local_variables=frame_locals
    )

    assert step0.local_variables["i"] == 0
    assert step1.local_variables["i"] == 1


def test_locals_snapshot_is_deep() -> None:
    """Test that a container mutated by the algorithm is captured per step."""
    # Mimics tracing a sort: the same list object is mutated in place
    arr = [3, 1, 2]
    before = ExecutionStep(
        line_number=1, event_type=EventType.LINE, step_index=0, local_variables={"arr": arr}
    )
    arr.sort()
    after = ExecutionStep(
        line_number=2, event_type=EventType.LINE, step_index=1, local_variables={"arr": arr}
    )

    assert before.local_variables["arr"] == [3, 1, 2]
    assert after.local_variables["arr"] == [1, 2, 3]


def test_uncopyable_locals_do_not_abort_a_step() -> None:
    """Test that a value which cannot be deep-copied is kept by reference."""

    class Uncopyable:
        def __deepcopy__(self, memo: dict[int, object]) -> "Uncopyable":
            raise TypeError("cannot copy")

    value = Uncopyable()
    step = ExecutionStep(
        line_number=1, event_type=EventType.LINE, step_index=0, local_variables={"handle": value}
    )
    assert step.local_variables["handle"] is value


def test_local_variables_are_read_only() -> None:
    """Test that a recorded snapshot cannot be mutated after construction."""
    step = ExecutionStep(
        line_number=1, event_type=EventType.LINE, step_index=0, local_variables={"x": 1}
    )
    with pytest.raises(TypeError):
        step.local_variables["x"] = 99  # type: ignore[index]


def test_execution_trace_creation() -> None:
    """Test that ExecutionTrace is initialized correctly."""
    step1 = ExecutionStep(line_number=10, event_type=EventType.CALL, step_index=0)
    step2 = ExecutionStep(line_number=11, event_type=EventType.LINE, step_index=1)
    trace = ExecutionTrace(
        steps=[step1, step2],
        metadata={"function_name": "foo", "inputs": [1, 2]},
    )
    assert list(trace.steps) == [step1, step2]
    assert trace.metadata == {"function_name": "foo", "inputs": [1, 2]}


def test_execution_trace_defaults() -> None:
    """Test that ExecutionTrace defaults are set correctly."""
    trace = ExecutionTrace(steps=[])
    assert list(trace.steps) == []
    assert trace.metadata == {}


def test_execution_trace_rejects_misordered_steps() -> None:
    """Test that step positions and step_index values must agree."""
    step_a = ExecutionStep(line_number=10, event_type=EventType.CALL, step_index=5)
    step_b = ExecutionStep(line_number=11, event_type=EventType.LINE, step_index=2)

    with pytest.raises(ValueError, match="position 0 claims step_index 5"):
        ExecutionTrace(steps=[step_a, step_b])


def test_execution_trace_containers_are_read_only() -> None:
    """Test that trace steps and metadata cannot be mutated after construction."""
    step = ExecutionStep(line_number=10, event_type=EventType.CALL, step_index=0)
    steps = [step]
    trace = ExecutionTrace(steps=steps, metadata={"function_name": "foo"})

    # Appending to the source list must not extend the recorded trace
    steps.append(ExecutionStep(line_number=11, event_type=EventType.LINE, step_index=1))
    assert len(trace.steps) == 1

    with pytest.raises(AttributeError):
        trace.steps.append(step)  # type: ignore[attr-defined]

    with pytest.raises(TypeError):
        trace.metadata["function_name"] = "bar"  # type: ignore[index]


def test_visualization_frame_creation() -> None:
    """Test that VisualizationFrame is initialized correctly."""
    frame = VisualizationFrame(
        state={"pointers": {"i": 0, "j": 5}, "highlights": [2, 3]},
        step_index=2,
    )
    assert frame.state == {"pointers": {"i": 0, "j": 5}, "highlights": [2, 3]}
    assert frame.step_index == 2


def test_visualization_frame_rejects_negative_index() -> None:
    """Test that a frame cannot point at a negative step."""
    with pytest.raises(ValueError, match="step_index cannot be negative"):
        VisualizationFrame(state={}, step_index=-1)


def test_visualization_frame_state_is_read_only() -> None:
    """Test that frame state cannot be mutated after construction."""
    frame = VisualizationFrame(state={"cursor": 0}, step_index=0)
    with pytest.raises(TypeError):
        frame.state["cursor"] = 1  # type: ignore[index]


def test_frozen_instances_reject_assignment() -> None:
    """Test that rebinding attributes raises FrozenInstanceError."""
    step = ExecutionStep(line_number=10, event_type=EventType.CALL, step_index=0)
    trace = ExecutionTrace(steps=[step])
    frame = VisualizationFrame(state={}, step_index=0)

    with pytest.raises(FrozenInstanceError):
        step.line_number = 11  # type: ignore[misc]

    with pytest.raises(FrozenInstanceError):
        trace.metadata = {}  # type: ignore[misc]

    with pytest.raises(FrozenInstanceError):
        frame.step_index = 1  # type: ignore[misc]
