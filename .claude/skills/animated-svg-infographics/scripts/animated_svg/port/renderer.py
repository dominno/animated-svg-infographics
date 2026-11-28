"""Output presentation is replaceable without changing the domain."""
from typing import Protocol, Tuple
from ..core.models import Beat, Composition


class Renderer(Protocol):
    def render(self, composition: Composition, beats: Tuple[Beat, ...]) -> str:
        """Return a complete self-contained document."""
        ...
