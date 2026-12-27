import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / 'videowatermark.py'


class WatermarkTest(unittest.TestCase):
    def test_bottom_right_after_autorotation(self):
        with tempfile.TemporaryDirectory() as tmp:
            def run(*args):
                try:
                    return subprocess.check_output(args, cwd=tmp, stderr=subprocess.PIPE)
                except subprocess.CalledProcessError as exc:
                    self.fail(exc.stderr.decode(errors='replace'))

            run('ffmpeg', '-f', 'lavfi', '-i', 'color=black:s=160x96',
                '-frames:v', '1', '-c:v', 'mpeg4', 'source.mp4')
            run('ffmpeg', '-f', 'lavfi', '-i', 'color=white:s=16x16',
                '-frames:v', '1', 'mark.png')

            for angle in (90, -90):
                with self.subTest(angle=angle):
                    run('ffmpeg', '-display_rotation', str(angle), '-i', 'source.mp4',
                        '-c', 'copy', f'input{angle}.mp4')
                    run(sys.executable, SCRIPT, '-s', '-m', '8', f'input{angle}.mp4', 'mark.png')
                    pixels = run('ffmpeg', '-i', f'input{angle}.watermark.mp4', '-frames:v', '1',
                                 '-pix_fmt', 'gray', '-f', 'rawvideo', '-')
                    # The displayed frame is 96x160. Check the mark's centre and margin.
                    self.assertEqual(len(pixels), 96 * 160)
                    self.assertGreater(pixels[144 * 96 + 80], 200)
                    self.assertLess(pixels[144 * 96 + 92], 50)
                    self.assertLess(pixels[156 * 96 + 80], 50)
