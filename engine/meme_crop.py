#!/usr/bin/env python3
"""Suggest the setup crop and box_top for a finished meme (Dec 9, 2026).

Finished memes show the caption first (crop [0,0,1,c]) and then the whole image.
Picking c by eye took 2-3 renders a night (descenders cut, or a sliver of the picture showing).
This finds where the caption's light band ends: the first run of rows that are mostly not
near-white after the text, and returns c just above it, plus a centred box_top.
Usage: python3 engine/meme_crop.py <image> [<image> ...]
"""
import sys
from PIL import Image

def suggest(path, white=225, need=0.6, run=4):
    im = Image.open(path).convert("L")
    w, h = im.size
    px = im.load()
    rows = []
    for y in range(h):
        n = sum(1 for x in range(0, w, 2) if px[x, y] >= white)
        rows.append(n / ((w + 1) // 2))
    # skip text rows: caption band = rows that are mostly white with dark glyphs.
    start = None
    for y in range(int(h * 0.04), int(h * 0.6)):
        if all(r < need for r in rows[y:y + run]):
            # a dark run; is it text (short) or the picture (long)? text lines are < ~7% of height
            span = 0
            while y + span < h and rows[y + span] < need:
                span += 1
            if span > h * 0.09:
                start = y
                break
    if start is None:
        return None
    crop = max(0.05, round(start / h - 0.004, 3))
    shown_h = 1080 * h / w
    box_top = int(max(300, min(600, (1680 - shown_h) / 2)))
    return {"crop": crop, "box_top": box_top, "size": [w, h]}

if __name__ == "__main__":
    for p in sys.argv[1:]:
        print(p, suggest(p))
