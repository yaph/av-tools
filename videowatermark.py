#!/usr/bin/env python
# -*- coding: utf-8 -*-
import argparse

import ffmpeg

from collections import namedtuple
from pathlib import Path


Coords = namedtuple('Coords', 'x y')


def get_watermark_coords(position, margin):
    # Let overlay use the actual frame dimensions after FFmpeg's autorotation.
    return Coords(
        x=f'main_w-overlay_w-{margin}' if position.endswith('r') else margin,
        y=f'main_h-overlay_h-{margin}' if position.startswith('b') else margin,
    )


parser = argparse.ArgumentParser(description='Add watermark image to video.')
parser.add_argument('video', type=str, help='The input video.')
parser.add_argument('watermark', type=str, help='The watermark image.')
parser.add_argument('-p', '--position', choices=['bl', 'br', 'tl', 'tr'], default='br', help='Position of watermark.')
parser.add_argument('-m', '--margin', type=float, default=0, help='Margin to main image borders.')
parser.add_argument('-s', '--silent', action='store_true', help='Set to silent if video hast no audio.')
argv = parser.parse_args()

p_video = Path(argv.video)
p_watermark = Path(argv.watermark)
p_output = p_video.parent.joinpath(f'{p_video.stem}.watermark{p_video.suffix}')

coords = get_watermark_coords(argv.position, argv.margin)

video = ffmpeg.input(p_video)
watermark = ffmpeg.input(p_watermark)

match argv.silent:
    case True:
        watermarked = ffmpeg.concat(video.overlay(watermark, x=coords.x, y=coords.y), v=1).node
    case _:
        watermarked = ffmpeg.concat(video.overlay(watermark, x=coords.x, y=coords.y), video.audio, v=1, a=1).node

ffmpeg.output(watermarked[0], p_output.as_posix(), vcodec='libx265').run()
