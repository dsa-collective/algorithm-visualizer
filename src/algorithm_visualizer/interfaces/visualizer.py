"""Interface definition for algorithm visualizers."""

from abc import ABC, abstractmethod

from algorithm_visualizer.models.domain import ExecutionTrace, VisualizationFrame


class BaseVisualizer(ABC):
    """Abstract base class representing a visualizer.

    Implementations consume an ExecutionTrace and produce a sequence of
    VisualizationFrames representing the visual progression.
    """

    @abstractmethod
    def visualize(self, trace: ExecutionTrace) -> list[VisualizationFrame]:
        """Visualize an execution trace, producing a sequence of visualization frames.

        Args:
            trace: The execution trace to process.

        Returns:
            A list of VisualizationFrame objects representing the visual steps.
        """
        raise NotImplementedError
