"""Interface definition for algorithm visual renderers."""

from abc import ABC, abstractmethod
from typing import Any

from algorithm_visualizer.models.domain import VisualizationFrame


class BaseRenderer(ABC):
    """Abstract base class representing a renderer.

    Implementations consume VisualizationFrames and produce visual output,
    such as terminal text, HTML files, or media formats.
    """

    @abstractmethod
    def render(self, frames: list[VisualizationFrame]) -> Any:
        """Render a sequence of visualization frames into an output format.

        Args:
            frames: The sequence of visualization frames to render.

        Returns:
            The rendered output (e.g., terminal text, HTML string, or binary stream).
        """
        pass
