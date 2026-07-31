"""Interface definition for algorithm visual renderers."""

from abc import ABC, abstractmethod
from collections.abc import Sequence

from algorithm_visualizer.models.domain import VisualizationFrame


class BaseRenderer[OutputT](ABC):
    """Abstract base class representing a renderer.

    Implementations consume VisualizationFrames and produce visual output,
    such as terminal text, HTML files, or media formats. The output type is a
    parameter, so ``BaseRenderer[str]`` and ``BaseRenderer[bytes]`` stay checkable
    at their call sites instead of degrading to Any.
    """

    @abstractmethod
    def render(self, frames: Sequence[VisualizationFrame]) -> OutputT:
        """Render a sequence of visualization frames into an output format.

        Args:
            frames: The sequence of visualization frames to render.

        Returns:
            The rendered output (e.g., terminal text, HTML string, or binary stream).
        """
        raise NotImplementedError
