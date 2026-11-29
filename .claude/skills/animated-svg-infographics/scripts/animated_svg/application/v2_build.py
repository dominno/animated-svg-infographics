"""Scene v2 application use case; adapters injected through the existing ports."""
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping
import hashlib
import json
import xml.etree.ElementTree as ET

from ..core.v2_scene import parse_v2, layout_v2, SceneV2Error
from ..core.contracts import GENERATOR, FORMAT_VERSION
from .. import __version__


def as_json(value):
    return json.dumps(value, ensure_ascii=False, indent=2, sort_keys=True, allow_nan=False) + "\n"


def digest(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def validate_svg_v2(document):
    try:
        root = ET.fromstring(document)
    except ET.ParseError as exc:
        raise SceneV2Error(f"Invalid SVG: {exc}") from exc
    if root.tag != "{http://www.w3.org/2000/svg}svg":
        raise SceneV2Error("SVG namespace is missing")
    ids = set()
    for element in root.iter():
        tag = element.tag.rsplit("}", 1)[-1]
        if tag in ("script", "foreignObject"):
            raise SceneV2Error("Executable SVG content is forbidden")
        identifier = element.attrib.get("id")
        if identifier in ids:
            raise SceneV2Error(f"Duplicate SVG ID: {identifier}")
        if identifier:
            ids.add(identifier)
        for name, value in element.attrib.items():
            attr = name.rsplit("}", 1)[-1]
            if attr.lower().startswith("on") or (attr in ("href", "src") and not value.startswith("#")):
                raise SceneV2Error("Unsafe SVG attribute")


@dataclass(frozen=True)
class BentoResult:
    paths: tuple
    manifest: dict
    validation: dict


def build_v2_bundle(data: dict, destination: Path, renderers: Mapping, store, overwrite=False):
    """One renderer port contract and one ArtifactStore for both v1 and v2."""
    expected = {"static.svg", "animated.svg", "index.html"}
    if set(renderers) != expected:
        raise SceneV2Error("Scene v2 requires static.svg, animated.svg and index.html renderers")
    scene = parse_v2(data)
    composition = layout_v2(scene)
    artifacts = {name: renderers[name].render(composition) for name in sorted(renderers)}
    for name in ("static.svg", "animated.svg"):
        validate_svg_v2(artifacts[name])
    artifacts["scene.json"] = as_json(data)
    validation = {
        "format_version": FORMAT_VERSION,
        "generator": GENERATOR,
        "scene_version": 2,
        "structural": {"status": "passed", "checks": ["scene v2", "panel bounds", "typed animations", "SVG XML", "unique SVG IDs"]},
        "browser": {"status": "not_run", "reason": "Run asvg.py inspect bundle/index.html --out qa"},
        "visual_review": {"status": "not_run", "reason": "Inspect actual wide, mobile and animated frames"},
        "factual_support": {"status": "not_verified", "reason": "Scene labels and numeric values are illustrative or user-provided; no automated fact checking"},
    }
    artifacts["validation.json"] = as_json(validation)
    manifest = {
        "format_version": FORMAT_VERSION, "generator": GENERATOR, "version": __version__,
        "scene_version": 2, "title": scene.title, "layout": "bento",
        "scene_sha256": digest(artifacts["scene.json"]),
        "canvas": {"width": composition.width, "height": composition.height},
        "duration_seconds": scene.duration,
        "artifacts": [{"path": name, "sha256": digest(content), "bytes": len(content.encode("utf-8"))}
                      for name, content in sorted(artifacts.items())],
    }
    artifacts["manifest.json"] = as_json(manifest)
    return BentoResult(store.write_bundle(destination, artifacts, overwrite=overwrite), manifest, validation)
