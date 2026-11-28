"""Build a validated, reproducible bundle through injected boundary objects."""
import hashlib
import json
import xml.etree.ElementTree as ET
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping, Tuple
from .. import __version__
from ..core.layout import layout_scene
from ..core.models import SceneError
from ..core.timeline import build_timeline
from ..core.validation import parse_scene
from ..port.artifact_store import ArtifactStore
from ..port.renderer import Renderer

GENERATOR = "animated-svg-infographics"
FORMAT_VERSION = 1


def json_text(value: object) -> str:
    return json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False) + "\n"


def document_hash(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _check_svg(document: str, name: str) -> None:
    try:
        root = ET.fromstring(document)
    except ET.ParseError as exc:
        raise SceneError(f"{name}: invalid SVG: {exc}") from exc
    if root.tag != "{http://www.w3.org/2000/svg}svg":
        raise SceneError(f"{name}: expected SVG namespace")
    ids = [element.attrib["id"] for element in root.iter() if "id" in element.attrib]
    if len(ids) != len(set(ids)):
        raise SceneError(f"{name}: duplicate SVG identifiers")
    for element in root.iter():
        if element.tag.rsplit("}", 1)[-1] in {"script", "foreignObject"}:
            raise SceneError(f"{name}: executable content is not allowed in portable SVG")
        for attr, value in element.attrib.items():
            local = attr.rsplit("}", 1)[-1]
            if local.lower().startswith("on"):
                raise SceneError(f"{name}: event handler is not allowed")
            if local in {"href", "src"} and not value.startswith("#"):
                raise SceneError(f"{name}: external resource is not allowed")


@dataclass(frozen=True)
class BuildResult:
    paths: Tuple[Path, ...]
    manifest: dict
    validation: dict


def build_bundle(data: dict, destination: Path, renderers: Mapping[str, Renderer],
                 store: ArtifactStore, overwrite: bool = False) -> BuildResult:
    """Validate and render everything before asking the store to write anything."""
    expected = {"static.svg", "animated.svg", "index.html"}
    if set(renderers) != expected:
        raise SceneError("Build requires static.svg, animated.svg, and index.html renderers")
    scene = parse_scene(data)
    composition = layout_scene(scene)
    beats = build_timeline(composition)
    artifacts = {name: renderers[name].render(composition, beats) for name in sorted(renderers)}
    for name in ("static.svg", "animated.svg"):
        _check_svg(artifacts[name], name)
    artifacts["scene.json"] = json_text(data)
    validation = {
        "format_version": FORMAT_VERSION,
        "generator": GENERATOR,
        "structural": {
            "status": "passed",
            "checks": ["scene schema", "graph references", "layout constraints",
                       "SVG XML", "unique SVG IDs", "portable SVG content"],
        },
        "browser": {"status": "not_run", "reason": "Run asvg.py inspect index.html --out qa"},
        "visual_review": {"status": "not_run", "reason": "Inspect actual rendered frames"},
        "factual_support": {
            "status": "not_verified",
            "reason": "Source references are validated structurally; their support is not verified automatically",
            "nodes": [{"id": node.id, "status": node.evidence, "source_ids": list(node.source_ids)}
                      for node in scene.nodes],
        },
    }
    artifacts["validation.json"] = json_text(validation)
    manifest = {
        "format_version": FORMAT_VERSION,
        "generator": GENERATOR,
        "version": __version__,
        "scene_sha256": document_hash(artifacts["scene.json"]),
        "title": scene.title,
        "layout": scene.layout,
        "duration_seconds": scene.duration,
        "canvas": {"width": composition.width, "height": composition.height},
        "artifacts": [{"path": name, "sha256": document_hash(content),
                       "bytes": len(content.encode("utf-8"))}
                      for name, content in sorted(artifacts.items())],
    }
    artifacts["manifest.json"] = json_text(manifest)
    paths = store.write_bundle(destination, artifacts, overwrite=overwrite)
    return BuildResult(paths, manifest, validation)
