"""Local persistence with exclusive creation and explicit managed replacement."""
import json
import os
import shutil
import tempfile
from pathlib import Path
from typing import Mapping, Tuple
from ..core.contracts import FORMAT_VERSION, GENERATOR
from ..core.models import SceneError


class FileArtifactStore:
    def write_bundle(self, destination: Path, artifacts: Mapping[str, str],
                     overwrite: bool = False) -> Tuple[Path, ...]:
        destination = Path(destination).absolute()
        if destination.is_symlink():
            raise SceneError("Output directory must not be a symbolic link")
        for name, content in artifacts.items():
            if not name or Path(name).name != name or name in {".", ".."}:
                raise SceneError("Artifact names must be plain filenames")
            if not isinstance(content, str):
                raise SceneError("Artifact content must be text")
        if not artifacts:
            raise SceneError("Cannot write an empty bundle")
        destination.parent.mkdir(parents=True, exist_ok=True)
        lock = destination.parent / ("." + destination.name + ".asvg.lock")
        try:
            fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY, 0o600)
        except FileExistsError as exc:
            raise SceneError(f"Another writer owns {lock}; inspect the owner before removing a stale lock") from exc
        stage = None
        try:
            with os.fdopen(fd, "w", encoding="utf-8") as stream:
                stream.write(str(os.getpid()))
            exists = destination.exists()
            if exists:
                self._check_replacement(destination, artifacts, overwrite)
            stage = Path(tempfile.mkdtemp(prefix="." + destination.name + ".stage-", dir=destination.parent))
            for name, content in artifacts.items():
                (stage / name).write_text(content, encoding="utf-8", newline="\n")
            if not exists:
                stage.rename(destination)
                stage = None
            else:
                # Each generated file is replaced atomically. Unrelated files stay intact.
                # This is not a multi-file transaction; the manifest is installed last.
                for name in sorted(artifacts, key=lambda item: item == "manifest.json"):
                    os.replace(stage / name, destination / name)
            return tuple(destination / name for name in sorted(artifacts))
        finally:
            if stage is not None:
                shutil.rmtree(stage)
            lock.unlink(missing_ok=True)

    @staticmethod
    def _check_replacement(destination: Path, artifacts: Mapping[str, str], overwrite: bool) -> None:
        if not overwrite:
            raise SceneError(f"Output already exists: {destination}; choose a new directory or use --force")
        manifest_path = destination / "manifest.json"
        if not destination.is_dir() or manifest_path.is_symlink():
            raise SceneError("--force requires a regular managed output directory")
        try:
            manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
            if (type(manifest["format_version"]) is not int
                    or manifest["format_version"] != FORMAT_VERSION):
                raise SceneError("--force requires manifest format_version to be the integer "
                                 + str(FORMAT_VERSION))
            managed = {item["path"] for item in manifest["artifacts"]} | {"manifest.json"}
        except SceneError:
            raise
        except (OSError, ValueError, TypeError, KeyError) as exc:
            raise SceneError("--force requires an intact generated manifest.json") from exc
        if manifest.get("generator") != GENERATOR or set(artifacts) != managed:
            raise SceneError("--force refuses an unrecognized bundle or mismatched artifact set")
        for name in artifacts:
            path = destination / name
            if path.is_symlink() or (path.exists() and not path.is_file()):
                raise SceneError(f"Refusing to replace non-regular artifact: {name}")
