"""Interface definition for algorithm execution tracers."""

from abc import ABC, abstractmethod
from collections.abc import Callable
from typing import Any

from algorithm_visualizer.models.domain import ExecutionTrace


class BaseTracer(ABC):
    """Abstract base class representing an algorithm execution tracer.

    Implementations will execute or step through a target function with given
    inputs to capture and produce an ExecutionTrace.
    """

    @abstractmethod
    def trace(self, func: Callable[..., Any], *args: Any, **kwargs: Any) -> ExecutionTrace:
        """Trace the execution of a function with inputs, producing an ExecutionTrace.

        Args:
            func: The target function to trace.
            *args: Positional arguments to pass to the function.
            **kwargs: Keyword arguments to pass to the function.

        Returns:
            An ExecutionTrace representing the steps taken during execution.
        """
        raise NotImplementedError
