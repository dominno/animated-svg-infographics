"""Immutable domain values. No filesystem, browser, or framework dependencies."""
from dataclasses import dataclass
from typing import Tuple


class SceneError(ValueError):
    """A brief or composition cannot be rendered without losing its contract."""


@dataclass(frozen=True)
class Source:
    id: str
    title: str
    url: str


@dataclass(frozen=True)
class Node:
    id: str
    label: str
    detail: str = ""
    evidence: str = "illustrative"
    source_ids: Tuple[str, ...] = ()


@dataclass(frozen=True)
class Edge:
    id: str
    from_id: str
    to_id: str
    label: str = ""


@dataclass(frozen=True)
class Scene:
    title: str
    description: str
    layout: str
    theme: str
    width: int
    height: int
    duration: float
    nodes: Tuple[Node, ...]
    edges: Tuple[Edge, ...]
    sources: Tuple[Source, ...] = ()
    language: str = "en"


@dataclass(frozen=True)
class PlacedNode:
    node: Node
    x: float
    y: float
    width: float
    height: float
    label_lines: Tuple[str, ...]
    detail_lines: Tuple[str, ...]


@dataclass(frozen=True)
class PlacedEdge:
    edge: Edge
    points: Tuple[Tuple[float, float], ...]
    label_x: float
    label_y: float


@dataclass(frozen=True)
class Composition:
    scene: Scene
    width: int
    height: int
    title_lines: Tuple[str, ...]
    nodes: Tuple[PlacedNode, ...]
    edges: Tuple[PlacedEdge, ...]


@dataclass(frozen=True)
class Chapter:
    """One reader-facing stage, not a low-level animation beat."""
    key: str
    time: float


@dataclass(frozen=True)
class Beat:
    target: str
    effect: str
    start: float
    duration: float
