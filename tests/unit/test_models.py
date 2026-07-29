"""Unit tests for algorithm visualizer domain models."""

from algorithm_visualizer.models.domain import (
    ExecutionStep,
    ExecutionTrace,
    VisualizationFrame,
)


def test_execution_step_creation() -> None:
    """Test that ExecutionStep is initialized with correct values and defaults."""
    step = ExecutionStep(
        line_number=42,
        event_type="line",
        local_variables={"x": 10},
        step_index=1,
        timestamp=0.1,
    )
    assert step.line_number == 42
    assert step.event_type == "line"
    assert step.local_variables == {"x": 10}
    assert step.step_index == 1
    assert step.timestamp == 0.1


def test_execution_step_defaults() -> None:
    """Test that ExecutionStep defaults are set correctly."""
    step = ExecutionStep(line_number=10, event_type="call")
    assert step.local_variables == {}
    assert step.step_index == 0
    assert step.timestamp == 0.0


def test_execution_trace_creation() -> None:
    """Test that ExecutionTrace is initialized correctly."""
    step1 = ExecutionStep(line_number=10, event_type="call", step_index=0)
    step2 = ExecutionStep(line_number=11, event_type="line", step_index=1)
    trace = ExecutionTrace(
        steps=[step1, step2],
        metadata={"function_name": "foo", "inputs": [1, 2]},
    )
    assert trace.steps == [step1, step2]
    assert trace.metadata == {"function_name": "foo", "inputs": [1, 2]}


def test_execution_trace_defaults() -> None:
    """Test that ExecutionTrace defaults are set correctly."""
    trace = ExecutionTrace(steps=[])
    assert trace.steps == []
    assert trace.metadata == {}


def test_visualization_frame_creation() -> None:
    """Test that VisualizationFrame is initialized correctly."""
    frame = VisualizationFrame(
        state={"pointers": {"i": 0, "j": 5}, "highlights": [2, 3]},
        step_index=2,
    )
    assert frame.state == {"pointers": {"i": 0, "j": 5}, "highlights": [2, 3]}
    assert frame.step_index == 2
