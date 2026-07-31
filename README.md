# Algorithm Visualizer

A core engine for capturing execution traces, representing state transitions, and generating visualizations.

## Development Setup

To set up the development environment, install the package and its development dependencies:

```bash
uv sync --all-extras --locked
```

To run linting and type checking:

```bash
uv run ruff check .
uv run ruff format --check .
uv run mypy src tests
```

## Running Tests

To run the test suite:

```bash
uv run pytest
```

## Usage

The pipeline has three stages. A `BaseTracer` records an `ExecutionTrace`, a
`BaseVisualizer` maps that trace to `VisualizationFrame`s, and a `BaseRenderer`
turns the frames into output. The renderer is generic in its output type, so
`BaseRenderer[str]` and `BaseRenderer[bytes]` stay checkable at the call site.

```python
from collections.abc import Callable, Sequence
from typing import Any

from algorithm_visualizer import (
    BaseRenderer,
    BaseTracer,
    BaseVisualizer,
    EventType,
    ExecutionStep,
    ExecutionTrace,
    VisualizationFrame,
)


class SimpleTracer(BaseTracer):
    def trace(self, func: Callable[..., Any], *args: Any, **kwargs: Any) -> ExecutionTrace:
        # A real tracer drives sys.settrace; step_index must match list position
        func(*args, **kwargs)
        return ExecutionTrace(
            steps=[
                ExecutionStep(
                    line_number=1,
                    event_type=EventType.CALL,
                    step_index=0,
                    local_variables={"n": 0},
                )
            ],
            metadata={"function_name": func.__name__},
        )


class SimpleVisualizer(BaseVisualizer):
    def visualize(self, trace: ExecutionTrace) -> list[VisualizationFrame]:
        return [
            VisualizationFrame(state=dict(step.local_variables), step_index=step.step_index)
            for step in trace.steps
        ]


class SimpleRenderer(BaseRenderer[str]):
    def render(self, frames: Sequence[VisualizationFrame]) -> str:
        return "\n".join(f"{frame.step_index}: {dict(frame.state)}" for frame in frames)


def demo(n: int) -> int:
    return n * 2


trace = SimpleTracer().trace(demo, 21)
frames = SimpleVisualizer().visualize(trace)
print(SimpleRenderer().render(frames))
```

`ExecutionStep` deep-copies the variables it is handed, so steps captured from a
live frame do not alias each other. Recorded traces, steps and frames are frozen
and expose their containers read-only.

## License

This project is licensed under the MIT License - see the LICENSE file for details.
