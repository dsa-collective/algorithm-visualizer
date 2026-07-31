"""Unit tests for algorithm visualizer abstract interfaces."""

from collections.abc import Callable, Sequence
from typing import Any

import pytest

from algorithm_visualizer.interfaces.renderer import BaseRenderer
from algorithm_visualizer.interfaces.tracer import BaseTracer
from algorithm_visualizer.interfaces.visualizer import BaseVisualizer
from algorithm_visualizer.models.domain import (
    ExecutionTrace,
    VisualizationFrame,
)


def test_cannot_instantiate_base_interfaces() -> None:
    """Test that abstract base classes cannot be instantiated directly."""
    with pytest.raises(TypeError):
        BaseTracer()  # type: ignore[abstract]

    with pytest.raises(TypeError):
        BaseVisualizer()  # type: ignore[abstract]

    with pytest.raises(TypeError):
        BaseRenderer[str]()  # type: ignore[abstract]


def test_interface_implementations() -> None:
    """Test that valid implementations of the interfaces can be instantiated."""

    class MockTracer(BaseTracer):
        def trace(self, func: Callable[..., Any], *args: Any, **kwargs: Any) -> ExecutionTrace:
            return ExecutionTrace(steps=[])

    class MockVisualizer(BaseVisualizer):
        def visualize(self, trace: ExecutionTrace) -> list[VisualizationFrame]:
            return []

    class MockRenderer(BaseRenderer[str]):
        def render(self, frames: Sequence[VisualizationFrame]) -> str:
            return "rendered"

    tracer = MockTracer()
    visualizer = MockVisualizer()
    renderer = MockRenderer()

    assert isinstance(tracer, BaseTracer)
    assert isinstance(visualizer, BaseVisualizer)
    assert isinstance(renderer, BaseRenderer)

    # Test invoking the mocked methods
    def dummy_func() -> None:
        pass

    trace = tracer.trace(dummy_func)
    assert list(trace.steps) == []

    frames = visualizer.visualize(trace)
    assert frames == []

    output = renderer.render(frames)
    assert output == "rendered"

    # Calling through to the abstract method fails at the mistake, not later
    with pytest.raises(NotImplementedError):
        BaseTracer.trace(tracer, dummy_func)

    with pytest.raises(NotImplementedError):
        BaseVisualizer.visualize(visualizer, trace)

    with pytest.raises(NotImplementedError):
        BaseRenderer.render(renderer, frames)
