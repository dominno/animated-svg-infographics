"""PNG header validation and trusted-input guard; browser integration in read-only CI."""
from pathlib import Path
import struct
import tempfile
import unittest
from tests.support import SKILL
from animated_svg.adapters.png_export import png_dimensions, export_png
from animated_svg.core.scene import SceneError


class PngTests(unittest.TestCase):
    def test_dimensions(self):
        raw=b"\x89PNG\r\n\x1a\n"+struct.pack(">I",13)+b"IHDR"+struct.pack(">II",1280,720)
        self.assertEqual(png_dimensions(raw),(1280,720))
        with self.assertRaises(SceneError):png_dimensions(b"not png")

    def test_untrusted_input_is_rejected(self):
        with tempfile.TemporaryDirectory() as work:
            player=Path(work)/"index.html"
            player.write_text("<script>alert(1)</script>",encoding="utf-8")
            output=Path(work)/"test.png"
            with self.assertRaises(SceneError):export_png(player,output)
            self.assertFalse(output.exists())
