"""MP4 frame timing, validation and trusted-input tests."""
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from tests.support import SKILL
from animated_svg.adapters.mp4_export import (
    validate_options, sample_times, encoding_command, verify_video, export_mp4,
)
from animated_svg.core.scene import SceneError


class Mp4Tests(unittest.TestCase):
    def test_exact_final_frame(self):
        times = sample_times(12, 30)
        self.assertEqual(len(times), 361)
        self.assertEqual(times[0], 0)
        self.assertEqual(times[-1], 12)
        self.assertEqual(times[1], 1 / 30)
        self.assertEqual(sample_times(2.01, 30)[-1], 2.01)
        loop = sample_times(12, 30, loop=True)
        self.assertEqual(len(loop), 360)
        self.assertEqual(loop[-1], 359 / 30)

    def test_invalid_options(self):
        for path, fps, hold, width in [
            ("preview.gif", 30, 1, 1280), ("preview.mp4", 0, 1, 1280),
            ("preview.mp4", 61, 1, 1280), ("preview.mp4", 30, float("nan"), 1280),
            ("preview.mp4", 30, 6, 1280), ("preview.mp4", 30, 1, 2000),
        ]:
            with self.subTest(path=path, fps=fps, hold=hold, width=width):
                with self.assertRaises(SceneError):
                    validate_options(Path(path), fps, hold, width)

    def test_encoding_settings(self):
        command = encoding_command("ffmpeg", Path("frames"), Path("test.mp4"), 30, 1280, 30)
        for flag in ("libx264", "yuv420p", "+faststart", "-an",
                     "scale=1280:-2:flags=lanczos,tpad=stop_mode=clone:stop=30"):
            self.assertIn(flag, command)

    @patch("animated_svg.adapters.mp4_export.subprocess.run")
    def test_probe_validation(self, run):
        video = {"codec_type": "video", "codec_name": "h264", "pix_fmt": "yuv420p",
                 "width": 1280, "height": 800, "avg_frame_rate": "30/1", "nb_frames": "391",
                 "duration": str(391 / 30)}
        run.return_value.stdout = json.dumps({"streams": [video]})
        self.assertEqual(verify_video("ffprobe", Path("test.mp4"), 30, 391, 1280), video)
        for key, value in [("codec_name", "mpeg4"), ("height", 801), ("nb_frames", "390"),
                           ("avg_frame_rate", "24/1"), ("duration", "1.0")]:
            run.return_value.stdout = json.dumps({"streams": [dict(video, **{key: value})]})
            with self.assertRaises(SceneError):
                verify_video("ffprobe", Path("test.mp4"), 30, 391, 1280)

    def test_webm_encoder_and_probe(self):
        command=encoding_command("ffmpeg",Path("frames"),Path("out.webm"),30,1280,0,"webm")
        self.assertIn("libvpx-vp9",command)
        self.assertNotIn("+faststart",command)
        video={"codec_type":"video","codec_name":"vp9","pix_fmt":"yuv420p","width":1280,
               "height":800,"avg_frame_rate":"30/1","nb_read_frames":"360"}
        with patch("animated_svg.adapters.mp4_export.subprocess.run") as run:
            run.return_value.stdout=json.dumps({"streams":[video],"format":{"duration":"12.0"}})
            self.assertEqual(verify_video("ffprobe",Path("out.webm"),30,360,1280,"webm")["codec_name"],"vp9")
            with self.assertRaises(SceneError):
                verify_video("ffprobe",Path("out.webm"),30,361,1280,"webm")

    def test_untrusted_player_rejected(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / "index.html"
            path.write_text("<script>throw new Error('untrusted')</script>", encoding="utf-8")
            output = Path(temp) / "test.mp4"
            with self.assertRaises(SceneError):
                export_mp4(path, output)
            self.assertFalse(output.exists())


if __name__ == "__main__":
    unittest.main()
