"""Acceptance rules for browser measurements; no DOM or browser dependency."""
from collections import Counter
import math


def _ids_issues(kind, observed, expected):
    actual, wanted = Counter(observed), Counter(expected)
    issues = []
    if actual != wanted:
        missing = sorted((wanted - actual).elements())
        extra = sorted((actual - wanted).elements())
        if missing:
            issues.append(f"Missing {kind}: {', '.join(missing)}")
        if extra:
            issues.append(f"Unexpected or duplicate {kind}: {', '.join(extra)}")
    return issues


def inventory_issues(observation, expected, variant):
    """Require the complete scene in exactly one active SVG variant."""
    roots = observation.get("variants", [])
    issues = _ids_issues("active variants", [root["variant"] for root in roots], [variant])
    if not expected["nodes"]:
        issues.append("The expected scene has no nodes")
    if len(roots) != 1 or roots[0]["variant"] != variant:
        return issues
    root = roots[0]
    for kind, observed, wanted in (
        ("nodes", [node["id"] for node in root["nodes"]], list(expected["nodes"])),
        ("edges", root["edges"], expected["edges"]),
        ("motion targets", [item["target"] for item in root["targets"]], expected["targets"]),
        ("edge labels", [item["target"] for item in root["labels"]], list(expected["labels"])),
    ):
        issues.extend(_ids_issues(kind, observed, wanted))
    return issues


def _finite(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def state_issues(observation, expected, variant, phase):
    issues = inventory_issues(observation, expected, variant)
    if issues:
        return issues
    for item in observation["variants"][0]["targets"]:
        target = item["target"]
        opacity = 0 if target.startswith("pulse-") or (phase == "initial" and target.startswith("node-")) else 1
        if not _finite(item["opacity"]) or abs(item["opacity"] - opacity) > 0.001:
            issues.append(f"{target}: expected opacity {opacity} in {phase} state")
        if target.startswith("edge-"):
            dash = 1 if phase == "initial" else 0
            if not _finite(item["dash"]) or abs(item["dash"] - dash) > 0.001:
                issues.append(f"{target}: expected stroke offset {dash} in {phase} state")
        if opacity and not item["rendered"]:
            issues.append(f"{target}: no rendered geometry in {phase} state")
    return issues


def seek_issues(first, repeated, expected, variant):
    issues = inventory_issues(first, expected, variant) + inventory_issues(repeated, expected, variant)
    if issues:
        return issues
    if first["variants"][0]["targets"] != repeated["variants"][0]["targets"]:
        issues.append("Repeated seek produced different measured states")
    return issues


def motion_issues(first, second, expected, variant, target):
    """Two visible measured points must differ, independently of seek repeatability."""
    issues = inventory_issues(first, expected, variant) + inventory_issues(second, expected, variant)
    if issues:
        return issues
    samples = [next((item for item in sample["variants"][0]["targets"]
                     if item["target"] == target), None) for sample in (first, second)]
    if any(item is None for item in samples):
        return [f"{target}: missing motion sample"]
    for item in samples:
        if not item["rendered"] or not _finite(item["opacity"]) or item["opacity"] <= 0:
            issues.append(f"{target}: token is not visible during its flow beat")
        if not all(_finite(item[axis]) for axis in ("x", "y")):
            issues.append(f"{target}: missing finite measured position")
    if not issues and math.hypot(samples[1]["x"] - samples[0]["x"],
                                 samples[1]["y"] - samples[0]["y"]) <= 0.01:
        issues.append(f"{target}: token did not move between samples inside its flow beat")
    return issues


def animation_issues(observation, expected, duration):
    animations = observation["animations"]
    issues = _ids_issues("animated motion targets", [item["target"] for item in animations if item["target"]],
                         expected["targets"])
    for item in animations:
        if (item["iterations"] != 1 or not _finite(item["duration"]) or item["duration"] <= 0
                or not _finite(item["delay"]) or item["delay"] < 0
                or item["delay"] + item["duration"] > duration * 1000 + 1):
            issues.append(f"{item['target'] or 'auxiliary animation'}: animation is not finite within the scene")
    return issues


def _inside(inner, outer, tolerance=1):
    return (inner["left"] >= outer["left"] - tolerance and inner["right"] <= outer["right"] + tolerance
            and inner["top"] >= outer["top"] - tolerance and inner["bottom"] <= outer["bottom"] + tolerance)


def _overlap(first, second):
    return (min(first["right"], second["right"]) - max(first["left"], second["left"]) > 1
            and min(first["bottom"], second["bottom"]) - max(first["top"], second["top"]) > 1)


def _text(value):
    return " ".join(value.split())


def geometry_issues(observation, expected, variant):
    issues = inventory_issues(observation, expected, variant)
    if issues:
        return issues
    root = observation["variants"][0]
    if observation["horizontal_overflow"]:
        issues.append("Horizontal page overflow")
    if len(root["titles"]) != 1 or _text(root["titles"][0]["text"]) != _text(expected["title"]):
        issues.append("Missing or incorrect visible title")
    for title in root["titles"]:
        if not _inside(title["bounds"], root["bounds"]):
            issues.append("Title outside SVG canvas")
    boxes = []
    for node in root["nodes"]:
        box, name = node["box"], node["id"]
        if box is None:
            issues.append(f"{name}: missing node box")
            continue
        if not _inside(box, root["bounds"]):
            issues.append(f"{name}: node outside SVG canvas")
        for role in ("label", "detail"):
            wanted = expected["nodes"][name][role]
            texts = [item for item in node["texts"] if item["role"] == role]
            if (wanted and len(texts) != 1) or (not wanted and texts):
                issues.append(f"{name}: missing or unexpected {role} text")
            elif wanted and _text(texts[0]["text"]) != _text(wanted):
                issues.append(f"{name}: incorrect {role} text")
        for item in node["texts"]:
            if not _inside(item["bounds"], box):
                issues.append(f"{name}: text outside node")
        for other_name, other in boxes:
            if _overlap(box, other):
                issues.append(f"{name}: node overlaps {other_name}")
        boxes.append((name, box))
    for index, label in enumerate(root["labels"]):
        name, bounds = label["target"], label["bounds"]
        if _text(label["text"]) != _text(expected["labels"][name]):
            issues.append(f"{name}: incorrect edge label text")
        if not _inside(bounds, root["bounds"]):
            issues.append(f"{name}: edge label outside SVG canvas")
        for node_name, box in boxes:
            if _overlap(bounds, box):
                issues.append(f"{name}: edge label overlaps node {node_name}")
        for other in root["labels"][:index]:
            if _overlap(bounds, other["bounds"]):
                issues.append(f"{name}: edge label overlaps {other['target']}")
    return issues
