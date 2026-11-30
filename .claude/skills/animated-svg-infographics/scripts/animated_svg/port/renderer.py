"""Render a validated, immutable composition into a self-contained artifact."""
from typing import Protocol

from ..core.scene import BentoComposition


class Renderer(Protocol):
    def render(self, composition: BentoComposition) -> str: ...
