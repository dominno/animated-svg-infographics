"""Renderer contracts: safe assets, equivalent content, and offline player."""
import json
from dataclasses import replace
import shutil
import subprocess
import sys
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

SKILL = Path(__file__).resolve().parents[1] / ".claude/skills/animated-svg-infographics"
sys.path.insert(0, str(SKILL / "scripts"))

from animated_svg.core.models import Beat, Composition, Edge, Node, PlacedEdge, PlacedNode, Scene, Source
from animated_svg.adapters.svg import SvgRenderer
from animated_svg.adapters.html import HtmlRenderer
from animated_svg.adapters.presentation import script_json, translations

NS = {"s": "http://www.w3.org/2000/svg"}


def fixture():
    nodes = (Node("task", "Zadanie <A>", "Żółć & zażółć", "user-provided"),
             Node("review", "Review", "Read </script> as content", "sourced", ("source",)))
    edge = Edge("check", "task", "review", "Send & review")
    scene = Scene("A < B & C", "An example </script> is text.", "process", "light", 720, 400, 4,
                  nodes, (edge,), (Source("source", "Example", "https://example.com/?x=1&y=2"),))
    placed = (PlacedNode(nodes[0], 32, 132, 260, 120, (nodes[0].label,), (nodes[0].detail,)),
              PlacedNode(nodes[1], 400, 132, 260, 120, (nodes[1].label,), (nodes[1].detail,)))
    paths = (PlacedEdge(edge, ((292, 192), (400, 192)), 346, 176),)
    beats = (Beat("node-task", "reveal", 0, .25), Beat("node-review", "reveal", .3, .25),
             Beat("edge-check", "draw", .6, .5), Beat("pulse-check", "flow", 1.2, 1.0))
    return Composition(scene, 720, 400, (scene.title,), placed, paths), beats


class RendererTests(unittest.TestCase):
    def test_svg_colors_are_resolved_for_nonbrowser_viewers(self):
        composition, beats = fixture()
        for theme in ("light", "dark", "blueprint"):
            composition = replace(composition, scene=replace(composition.scene, theme=theme))
            for animated in (False, True):
                output = SvgRenderer(animated=animated).render(composition, beats)
                self.assertNotIn("var(", output, (theme, animated))
                self.assertNotRegex(output, r"--[a-z-]+\s*:")
                self.assertRegex(output, r"fill:#[0-9a-f]{6}")

    def test_polish_localizes_controls_status_evidence_and_svg_eyebrow(self):
        composition, beats = fixture()
        composition = replace(composition, scene=replace(composition.scene, language="pl"))
        output = HtmlRenderer().render(composition, beats)
        for phrase in ("Odtwórz", "Widok całości", "Oś czasu", "Sterowanie odtwarzaniem",
                       "Pełny widok", "Treść i źródła", "Podane przez użytkownika"):
            self.assertIn(phrase, output)
        self.assertIn('lang="pl"', output)
        self.assertIn("PROCES / INFOGRAFIKA SVG", output)
        self.assertIn('"pause":"Wstrzymaj"', output)
        self.assertNotIn('aria-label="Playback controls"', output)

    def test_portable_svg_is_xml_with_unique_references_and_no_scripts(self):
        composition, beats = fixture()
        output = SvgRenderer(animated=True).render(composition, beats)
        root = ET.fromstring(output)
        ids = [e.attrib["id"] for e in root.iter() if "id" in e.attrib]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(root.tag, "{http://www.w3.org/2000/svg}svg")
        self.assertFalse(root.findall(".//s:script", NS))
        self.assertFalse(root.findall(".//s:foreignObject", NS))
        self.assertFalse(any("href" in k for e in root.iter() for k in e.attrib))
        self.assertIn("prefers-reduced-motion", output)
        self.assertNotIn("infinite", output)
        self.assertIn("Zadanie &lt;A&gt;", output)

    def test_static_and_animated_preserve_same_visible_information(self):
        composition, beats = fixture()
        texts = []
        for animated in (False, True):
            root = ET.fromstring(SvgRenderer(animated=animated).render(composition, beats))
            texts.append(["".join(t.itertext()) for t in root.findall(".//s:text", NS)])
        self.assertEqual(texts[0], texts[1])
        self.assertIn("Żółć & zażółć", texts[0])
        self.assertIn("Read </script> as content", texts[0])

    def test_static_nodes_and_edges_are_visible_without_animation(self):
        composition, beats = fixture()
        root = ET.fromstring(SvgRenderer().render(composition, beats))
        for el in root.iter():
            target = el.attrib.get("data-motion-target", "")
            if target.startswith(("node-", "edge-")):
                self.assertNotEqual(el.attrib.get("opacity"), "0")
        self.assertNotIn("@keyframes", ET.tostring(root, encoding="unicode"))

    def test_html_embeds_no_external_runtime_and_escapes_script_breakout(self):
        composition, beats = fixture()
        output = HtmlRenderer().render(composition, beats)
        self.assertNotIn('<script src=', output)
        self.assertNotIn('<link ', output)
        self.assertIn('id="asvg-timeline"', output)
        self.assertIn('id="asvg-play"', output)
        self.assertIn("window.infographic", output)
        self.assertIn("An example &lt;/script&gt; is text.", output)
        self.assertIn('data-asvg-variant="compact"', output)
        # Only the deliberate JSON and runtime script tags may close.
        self.assertEqual(output.count("</script>"), 2)

    def test_script_json_does_not_terminate_html_script_blocks(self):
        payload = {"title": "</script><script>throw Error('bad')</script>\u2028"}
        encoded = script_json(payload)
        self.assertNotIn("</script>", encoded)
        self.assertEqual(json.loads(encoded), payload)

    def test_player_javascript_is_syntactically_valid(self):
        node = shutil.which("node")
        if node is None:
            self.skipTest("Node is optional and unavailable")
        result = subprocess.run([node, "--check", str(SKILL / "assets/player.js")],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_namespaces_do_not_collide_when_two_svgs_are_embedded(self):
        composition, beats = fixture()
        first = ET.fromstring(SvgRenderer(prefix="wide").render(composition, beats))
        second = ET.fromstring(SvgRenderer(prefix="compact").render(composition, beats))
        one = {e.attrib["id"] for e in first.iter() if "id" in e.attrib}
        two = {e.attrib["id"] for e in second.iter() if "id" in e.attrib}
        self.assertFalse(one.intersection(two))

    def test_player_seek_play_pause_and_reduced_motion_contract(self):
        node = shutil.which("node")
        if node is None:
            self.skipTest("Node is optional and unavailable")
        # Execute the production player against a small DOM contract. This checks
        # state/control behavior, not browser paint, font metrics, or screenshots.
        harness = r'''
const fs = require('node:fs');
const vm = require('node:vm');
const assert = require('node:assert/strict');
class Element {
  constructor(dataset = {}) { this.dataset = dataset; this.style = {}; this.attrs = {}; this.listeners = {}; }
  setAttribute(k,v) { this.attrs[k] = v; }
  addEventListener(k,fn) { this.listeners[k] = fn; }
}
const targets = [], arrows = [], labels = [], pulses = [];
for (let i = 0; i < 2; i++) {
  const a = new Element({motionTarget:'node-task'});
  const b = new Element({motionTarget:'node-review'});
  const edge = new Element({motionTarget:'edge-check'});
  edge.getTotalLength = () => 100;
  edge.getPointAtLength = n => ({x:n, y:40+i});
  const pulse = new Element({motionTarget:'pulse-check',pathTarget:'edge-check'});
  pulse.closest = () => ({querySelector: () => edge});
  targets.push(a,b,edge,pulse); pulses.push(pulse);
  arrows.push(new Element({arrowFor:'edge-check'}));
  labels.push(new Element({edgeLabelFor:'edge-check'}));
}
const root = new Element();
root.querySelectorAll = selector => ({
  '[data-motion-target]':targets, '[data-arrow-for]':arrows,
  '[data-edge-label-for]':labels, '[data-path-target]':pulses
})[selector];
const elements = {'asvg-player':root};
for (const id of ['asvg-play','asvg-overview','asvg-timeline','asvg-time','asvg-status']) elements[id] = new Element();
elements['asvg-data'] = {textContent:JSON.stringify({durationSeconds:4,language:'pl',ui:JSON.parse(process.argv[2]),beats:[
  {target:'node-task',effect:'reveal',start:0,duration:.25},
  {target:'node-review',effect:'reveal',start:.3,duration:.25},
  {target:'edge-check',effect:'draw',start:.6,duration:.5},
  {target:'pulse-check',effect:'flow',start:1.2,duration:1}
]})};
const preference = new Element(); preference.matches = false;
const document = {getElementById:id=>elements[id], addEventListener:()=>{}, hidden:false};
const window = {matchMedia:()=>preference, addEventListener:()=>{}};
let scheduled;
vm.runInNewContext(fs.readFileSync(process.argv[1],'utf8'), {
  document, window, performance:{now:()=>2000},
  requestAnimationFrame:fn=>{scheduled=fn;return 1;}, cancelAnimationFrame:()=>{scheduled=null;}
});
const api = window.infographic;
assert.equal(api.getTime(),4);
assert.equal(api.isPlaying(),false);
assert.equal(elements['asvg-play'].textContent,'Odtwórz');
assert.equal(elements['asvg-status'].textContent,'Pełny widok');
assert.equal(elements['asvg-time'].textContent,'4,0 / 4,0 s');
const snapshot = () => JSON.stringify(targets.map(e=>({style:e.style,attrs:e.attrs})));
api.renderAt(3); const expected = snapshot();
api.renderAt(.2); assert.notEqual(snapshot(),expected);
api.renderAt(3); assert.equal(snapshot(),expected);
api.renderAt(1.7); assert.equal(pulses[0].style.opacity,'1');
assert.equal(pulses[0].attrs.cx,'50');
api.renderAt(.2); assert.equal(pulses[0].style.opacity,'0');
assert.equal(pulses[0].attrs.cx,'0');
api.showStatic(); api.play(); assert.equal(api.isPlaying(),true);
assert.equal(elements['asvg-play'].textContent,'Wstrzymaj');
assert.equal(elements['asvg-status'].textContent,'Odtwarzanie');
scheduled(2500); assert.equal(api.getTime(),.5);
api.pause(); assert.equal(api.isPlaying(),false);
assert.equal(elements['asvg-status'].textContent,'Wstrzymano');
elements['asvg-timeline'].value='1.1'; elements['asvg-timeline'].listeners.input();
assert.equal(api.getTime(),1.1);
api.play(); preference.matches=true; preference.listeners.change();
assert.equal(api.isPlaying(),false); assert.equal(api.getTime(),4);
assert.equal(elements['asvg-play'].disabled,true);
assert.equal(elements['asvg-status'].textContent,JSON.parse(process.argv[2]).reducedMotion);
api.play(); assert.equal(api.isPlaying(),false);
assert.throws(()=>api.renderAt(NaN));
'''
        result = subprocess.run([node, "-e", harness, str(SKILL / "assets/player.js"),
                                 json.dumps(translations("pl"), ensure_ascii=False)],
                                capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == "__main__":
    unittest.main()
