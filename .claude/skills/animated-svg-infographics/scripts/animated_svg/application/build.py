"""Scene application use case; adapters injected through the existing ports."""
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping
import hashlib
import json
import xml.etree.ElementTree as ET

from ..core.scene import parse_scene, layout_scene, SceneError
from ..core.contracts import GENERATOR, FORMAT_VERSION
from .. import __version__


def as_json(value):
    return json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False) + "\n"


def digest(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def validate_svg(document):
    try:
        root = ET.fromstring(document)
    except ET.ParseError as exc:
        raise SceneError(f"Invalid SVG: {exc}") from exc
    if root.tag != "{http://www.w3.org/2000/svg}svg":
        raise SceneError("SVG namespace is missing")
    ids = set()
    for element in root.iter():
        tag = element.tag.rsplit("}", 1)[-1]
        if tag in ("script", "foreignObject"):
            raise SceneError("Executable SVG content is forbidden")
        identifier = element.attrib.get("id")
        if identifier in ids:
            raise SceneError(f"Duplicate SVG ID: {identifier}")
        if identifier:
            ids.add(identifier)
        for name, value in element.attrib.items():
            attr = name.rsplit("}", 1)[-1]
            if attr.lower().startswith("on") or (attr in ("href", "src") and not value.startswith("#")):
                raise SceneError("Unsafe SVG attribute")


@dataclass(frozen=True)
class BentoResult:
    paths: tuple
    manifest: dict
    validation: dict


def build_bundle(data: dict, destination: Path, renderers: Mapping, store, overwrite=False):
    """One renderer port and one artifact-store port for the canonical scene."""
    expected = {"static.svg", "animated.svg", "index.html"}
    if set(renderers) != expected:
        raise SceneError("Scene requires static.svg, animated.svg and index.html renderers")
    scene = parse_scene(data)
    composition = layout_scene(scene)
    artifacts = {name: renderers[name].render(composition) for name in sorted(renderers)}
    for name in ("static.svg", "animated.svg"):
        validate_svg(artifacts[name])
    artifacts["scene.json"] = as_json(data)
    validation = {
        "format_version": FORMAT_VERSION,
        "generator": GENERATOR,
        "scene_version": 1,
        "structural": {"status": "passed", "checks": ["scene", "panel bounds", "typed animations", "SVG XML", "unique SVG IDs"]},
        "browser": {"status": "not_run", "reason": "Run asvg.py inspect bundle/index.html --out qa"},
        "visual_review": {"status": "not_run", "reason": "Inspect actual wide, mobile and animated frames"},
        "factual_support": {"status": "not_verified", "reason": "Scene labels and numeric values are illustrative or user-provided; no automated fact checking"},
    }
    artifacts["validation.json"] = as_json(validation)
    manifest = {
        "format_version": FORMAT_VERSION, "generator": GENERATOR, "version": __version__,
        "scene_version": 1, "title": scene.title, "layout": scene.layout_kind,
        "scene_sha256": digest(artifacts["scene.json"]),
        "canvas": {"width": composition.width, "height": composition.height},
        "duration_seconds": scene.duration,
        "artifacts": [{"path": name, "sha256": digest(content), "bytes": len(content.encode("utf-8"))}
                      for name, content in sorted(artifacts.items())],
    }
    artifacts["manifest.json"] = as_json(manifest)
    return BentoResult(store.write_bundle(destination, artifacts, overwrite=overwrite), manifest, validation)
