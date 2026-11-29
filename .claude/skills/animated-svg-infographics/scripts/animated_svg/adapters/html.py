"""Self-contained, responsive SVG player; no runtime network dependencies."""
from dataclasses import asdict
from pathlib import Path

from animated_svg.core.layout import layout_scene
from animated_svg.core.timeline import build_chapters
from animated_svg.core.models import Composition, Beat
from animated_svg.adapters.presentation import script_json, seconds, text, theme_variables, translations
from animated_svg.adapters.svg import SvgRenderer

_SKILL = Path(__file__).resolve().parents[3]
_ASSETS = _SKILL / "assets"


def _source_link(source):
    return (f'<a href="{text(source.url)}" rel="noreferrer noopener" '
            f'target="_blank" data-source-id="{text(source.id)}">{text(source.title)}</a>')


def _node_evidence(node, sources, ui):
    references = ''.join(f'<li>{_source_link(sources[source_id])}</li>'
                         for source_id in node.source_ids)
    source_list = f'<ul>{references}</ul>' if references else ''
    return (f'<li data-provenance-node="{text(node.id)}"><strong>{text(node.label)}</strong>: '
            f'{text(ui["evidence"][node.evidence])}{source_list}</li>')


class HtmlRenderer:
    def render(self, composition: Composition, beats: tuple[Beat, ...]) -> str:
        scene = composition.scene
        ui = translations(scene.language)
        compact = layout_scene(scene, compact=True)
        desktop_svg = SvgRenderer(prefix="wide").render(composition, beats)
        compact_svg = SvgRenderer(prefix="compact").render(compact, beats)
        data = script_json({"durationSeconds": scene.duration, "language": scene.language, "ui": ui,
                            "beats": [asdict(beat) for beat in beats],
                            "chapters": [asdict(chapter) for chapter in build_chapters(beats, scene.duration)]})
        css = (_ASSETS / "player.css").read_text(encoding="utf-8")
        javascript = (_ASSETS / "player.js").read_text(encoding="utf-8")
        license_notice = (_SKILL / "LICENSE").read_text(encoding="utf-8").strip()
        sources_by_id = {source.id: source for source in scene.sources}
        evidence = ''.join(_node_evidence(node, sources_by_id, ui) for node in scene.nodes)
        sources = ''.join(f'<li>{_source_link(source)}</li>' for source in scene.sources)
        source_list = f'<ol>{sources}</ol>' if sources else f'<p>{text(ui["noSources"])}</p>'
        return f'''<!doctype html>
<html lang="{text(scene.language)}">
<head>
<meta charset="utf-8">
<!--
License for the embedded animated-svg-infographics player JavaScript and CSS.
This notice does not license user-supplied scene content, data, or source material.

{license_notice}
-->
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta name="color-scheme" content="{'dark' if scene.theme != 'light' else 'light'}">
<title>{text(scene.title)}</title>
<style>:root{{{theme_variables(scene.theme)}}}\n{css}</style>
</head>
<body>
<main id="asvg-player">
  <header class="asvg-introduction">
    <h1 class="asvg-sr-only">{text(scene.title)}</h1>
    <p>{text(scene.description)}</p>
  </header>
  <section class="asvg-stage" aria-label="{text(ui['diagram'])}">
    <div class="asvg-wide">{desktop_svg}</div>
    <div class="asvg-compact">{compact_svg}</div>
  </section>
  <section class="asvg-controls" aria-label="{text(ui['controls'])}">
    <div class="asvg-timeline-label">
      <label for="asvg-timeline">{text(ui['timeline'])}</label>
      <output id="asvg-time" for="asvg-timeline">{seconds(scene.duration, scene.language)} / {seconds(scene.duration, scene.language)} s</output>
    </div>
    <div class="asvg-control-row">
      <button id="asvg-play" type="button" aria-label="{text(ui['playFromStart'])}">{text(ui['play'])}</button>
      <button id="asvg-overview" type="button" class="asvg-secondary">{text(ui['overview'])}</button>
      <button id="asvg-prev" type="button" class="asvg-secondary" aria-label="{text(ui['previousStepAria'])}">{text(ui['previousStep'])}</button>
      <button id="asvg-step" type="button" class="asvg-secondary" aria-label="{text(ui['nextStepAria'])}">{text(ui['nextStep'])}</button>
      <input id="asvg-timeline" type="range" min="0" max="{scene.duration}" step="0.01"
             value="{scene.duration}" aria-label="{text(ui['timelineAria'])}">
    </div>
    <p id="asvg-status" role="status" aria-live="polite">{text(ui['complete'])}</p>
  </section>
  <details class="asvg-provenance">
    <summary>{text(ui['provenance'])}</summary>
    <p>{text(ui['provenanceNote'])}</p>
    <ul>{evidence}</ul>
    {source_list}
  </details>
  <noscript><p>{text(ui['noScript'])}</p></noscript>
</main>
<script id="asvg-data" type="application/json">{data}</script>
<script>{javascript}</script>
</body>
</html>
'''
