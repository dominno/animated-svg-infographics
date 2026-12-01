"""Safe, loss-aware import of static vector geometry."""
import json
from pathlib import Path
import tempfile
import unittest
from tests.support import SKILL
from animated_svg.adapters.svg_import import import_svg, path_data
from animated_svg.core.artboard import flatten
from animated_svg.core.scene import parse_scene, layout_scene, SceneError
from animated_svg.adapters.svg import SvgRenderer
from animated_svg.application.build import validate_svg

SVG = b'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 480">
<title>Imported mechanism</title><desc>Static vector example.</desc>
<g id="motor" transform="translate(200 180) rotate(15)" fill="#abc" stroke="#246">
  <rect id="case" x="-80" y="-50" width="160" height="100" rx="8"/>
  <path id="curve" d="M-50 0 c10 -40 60 -40 90 0 s20 30 40 0" fill="none" stroke-width="3"/>
  <circle id="rotor" cx="0" cy="0" r="20" style="fill:rgb(10,20,30);fill-opacity:.5"/>
</g>
<text x="320" y="400" text-anchor="middle" font-family="sans-serif" font-weight="bold">Motor &amp; rotor</text>
</svg>'''


class SvgImportTests(unittest.TestCase):
    def test_import_preserves_shapes_hierarchy_and_safe_paint(self):
        data=import_svg(SVG)
        scene=parse_scene(data)
        self.assertEqual(scene.layout_kind,"canvas")
        self.assertEqual((scene.width,scene.canvas_height),(640,480))
        objs={x["id"]:x for x in flatten(scene.panels[0].data["objects"])}
        self.assertEqual(objs["case"]["fill"],"#aabbcc")
        self.assertEqual(objs["rotor"]["fill"],"#0a141e")
        self.assertEqual(objs["rotor"]["fill_opacity"],.5)
        self.assertEqual(objs["curve"]["commands"][2][0],"C")
        result=SvgRenderer().render(layout_scene(scene))
        validate_svg(result)
        self.assertIn("Motor &amp; rotor",result)
        self.assertIn("rotate(15",result)
        self.assertEqual(import_svg(SVG),data)

    def test_relative_path_commands(self):
        self.assertEqual(path_data("M1 2h3v4l-3 -4z"),[["M",1,2],["L",4,2],["L",4,6],["L",1,2],["Z"]])
        self.assertEqual(path_data("M0 0Q5 10 10 0T20 0")[-1],["Q",15,-10,20,0])

    def test_reject_unsafe_and_unsupported_svg(self):
        prefix='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 480">'
        for element in (
            '<script>alert(1)</script>', '<foreignObject/>',
            '<image href="https://example.com/a.png"/>',
            '<rect width="30" height="30" onload="alert(1)"/>',
            '<rect width="30" height="30" fill="url(https://example.com)"/>',
            '<style>rect{fill:red}</style>', '<use href="#external"/>',
            '<path d="M0 0A10 10 0 0 0 20 20"/>',
            '<rect width="30" height="30" transform="skewX(20)"/>',
            '<text x="10" y="10"><tspan>nested</tspan></text>',
        ):
            with self.subTest(element=element),self.assertRaises(SceneError):
                import_svg((prefix+element+"</svg>").encode())
        with self.assertRaises(SceneError):
            import_svg(('<!DOCTYPE svg [<!ENTITY x "test">]>'+prefix+'<text>&x;</text></svg>').encode())
