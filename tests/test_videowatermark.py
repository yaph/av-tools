import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / 'videowatermark.py'


class WatermarkTest(unittest.TestCase):
    def test_watermark_corners(self):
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

            for angle in (0, 90, -90):
                source = 'source.mp4'
                if angle:
                    source = f'input{angle}.mp4'
                    run('ffmpeg', '-display_rotation', str(angle), '-i', 'source.mp4',
                        '-c', 'copy', source)

                width, height = (96, 160) if angle else (160, 96)
                for position, left, top in (
                    ('tl', 8, 8),
                    ('tr', width - 24, 8),
                    ('bl', 8, height - 24),
                    ('br', width - 24, height - 24),
                ):
                    with self.subTest(angle=angle, position=position):
                        # Exercise the default bottom-right position as well.
                        options = [] if position == 'br' else ['-p', position]
                        output = Path(tmp) / f'{Path(source).stem}.watermark.mp4'
                        output.unlink(missing_ok=True)
                        run(sys.executable, SCRIPT, '-s', '-m', '8', *options, source, 'mark.png')
                        pixels = run('ffmpeg', '-i', output, '-frames:v', '1',
                                     '-pix_fmt', 'gray', '-f', 'rawvideo', '-')
                        self.assertEqual(len(pixels), width * height)
                        # Threshold lossy grayscale output to locate the entire 16x16 mark.
                        actual = {i for i, value in enumerate(pixels) if value > 128}
                        expected = {y * width + x for y in range(top, top + 16)
                                    for x in range(left, left + 16)}
                        self.assertEqual(actual, expected)
