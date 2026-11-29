#!/usr/bin/env python3
"""Regenerate the compact README preview from a full animated bento GIF.

Developer-only utility; requires Pillow. The core renderer remains stdlib-only.
"""
import argparse
from pathlib import Path
from PIL import Image


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--source', type=Path, required=True, help='Full, reviewed bento GIF')
    parser.add_argument('--out', type=Path, default=Path('docs/images/bento-animation.gif'))
    parser.add_argument('--force', action='store_true')
    args = parser.parse_args()
    if args.out.exists() and not args.force:
        parser.error('Output exists; add --force after reviewing the source')
    with Image.open(args.source) as gif:
        if gif.format != 'GIF' or gif.n_frames < 10:
            parser.error('Expected an animated GIF with at least 10 frames')
        width, frames_count = 360, 10
        height = round(gif.height * width / gif.width)
        frames = []
        for i in range(frames_count):
            idx = round(i * (gif.n_frames - 1) / (frames_count - 1))
            gif.seek(idx)
            frame = gif.convert('RGB').resize((width, height), Image.Resampling.LANCZOS)
            frames.append(frame.quantize(colors=32, method=Image.Quantize.MEDIANCUT,
                                         dither=Image.Dither.NONE))
    duration = [round(6800 / frames_count / 10) * 10] * frames_count
    duration[-1] += 800
    args.out.parent.mkdir(parents=True, exist_ok=True)
    frames[0].save(args.out, format='GIF', save_all=True, append_images=frames[1:],
                   duration=duration, loop=0, disposal=2, optimize=True)
    print(f'{args.out}: {args.out.stat().st_size} bytes, {frames_count} sampled frames')


if __name__ == '__main__':
    main()
