"""Persistence protocol; application code never imports filesystem adapters."""
from pathlib import Path
from typing import Mapping, Protocol, Tuple


class ArtifactStore(Protocol):
    def write_bundle(self, destination: Path, artifacts: Mapping[str, str],
                     overwrite: bool = False) -> Tuple[Path, ...]: ...
