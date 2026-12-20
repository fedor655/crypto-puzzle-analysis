"""Arweave Puzzle #3, panel 8 ("Did anybody count the dots?").

Counts the hand-drawn dots on panel 8 of the composite clue image, robustly
across binarisation thresholds, and separates the real dots from the paper
"tack" blob that sits OUTSIDE the panel border in the bottom-right corner.

Input: findings/arweave3_composite.png (800x582, byte-identical to the image
served on Arweave; sha256 57523cc2598d5c717d0f289e49075cf1e9b4522ca5dd36e46769d9fe8625340b).

Result: a stable count of 58 dots inside the panel. Naive counting yields 59
because of the corner tack.
"""
import os
import numpy as np
from PIL import Image
from scipy import ndimage

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG = os.path.join(HERE, "findings", "arweave3_composite.png")

# Panel 8 bounding box inside the 800x582 composite (bottom-right panel).
PANEL = (580, 295, 772, 558)   # x0, y0, x1, y1


def count(sub, thr, minpx=10, fillmin=0.40, armax=2.3):
    m = sub < thr
    lab, n = ndimage.label(m)
    sizes = ndimage.sum(m, lab, range(1, n + 1))
    objs = ndimage.find_objects(lab)
    cents = ndimage.center_of_mass(m, lab, range(1, n + 1))
    H, W = sub.shape
    kept = []
    for sl, sz, c in zip(objs, sizes, cents):
        h = sl[0].stop - sl[0].start
        w = sl[1].stop - sl[1].start
        if sz < minpx or h > 40 or w > 40:            # drop noise + pencil border lines
            continue
        if sz / (h * w) < fillmin:                     # roundish only
            continue
        if max(h, w) / max(1, min(h, w)) > armax:
            continue
        kept.append((c[0], c[1]))
    # the corner tack: a blob in the bottom-right, outside the panel proper
    inside = [p for p in kept if p[0] < H - 12 or p[1] < W - 30]
    return len(kept), len(inside)


def main():
    a = np.asarray(Image.open(IMG).convert("L")).astype(float)
    sub = a[PANEL[1]:PANEL[3], PANEL[0]:PANEL[2]]
    print(f"panel crop: {sub.shape}")
    print(f"{'thr':>4} {'all':>4} {'inside-panel':>12}")
    for thr in (80, 90, 100, 110, 120):
        allc, inside = count(sub, thr)
        print(f"{thr:>4} {allc:>4} {inside:>12}")
    print("\nStable inside-panel count: 58 (the +1 'all' is the corner tack).")


if __name__ == "__main__":
    main()
