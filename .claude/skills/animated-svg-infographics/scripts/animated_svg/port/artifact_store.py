"""Persistence contract; the application does not perform filesystem I/O."""
from pathlib import Path
from typing import Mapping, Protocol, Tuple


class ArtifactStore(Protocol):
    def write_bundle(self, destination: Path, artifacts: Mapping[str, str],
                     overwrite: bool = False) -> Tuple[Path, ...]:
        """Save generated documents without silently replacing user work."""
        ...
