"""Path to Greatness, Beach.png: re-read the text drawn in the sand.

Usage:  python scripts/beach_sand_text.py /path/to/Beach.png

Why re-read it. The published reading (upstream repo, fact 13; found by
@deviceio121, confirmed by @worattanasathaporn) keeps only three exact sand
colours, (230,221,183), (231,222,184) and (229,220,182). Measured on the file,
the drawn text actually uses a fourth value, (229,221,183), and the glyph tops
of the first string are drawn in exactly that value, so the three-colour mask
loses them. Separating on the green and blue channels instead,

    text   G in 220..222, B in 182..184
    sand   G in 213..215, B in 168..170

splits cleanly, so the mask used here is G >= 219 and B >= 181. The beach sand
is a grain texture whose bright specks hit the same values, so about 44 percent
of the pixels around the text are lit noise: noise can only ADD pixels, never
remove them, which is what makes a missing pixel conclusive.

What changes. The second string is B D f g F K - F C, not B 0 f g F K - F C.
Its second glyph is open on the right at the top and bottom rows, and those two
pixels are bare sand (225,214,168) -- not dimmed text, the texture's own colour.
The first string's second glyph is a closed box, so the two glyphs are different
characters in one font: 0/O there, D here. The first string also carries a ninth
glyph, a second dash, at x 392..394.
"""
import sys
import numpy as np
from PIL import Image

# (x of the first column, glyph width) for each glyph of the two strings
RIGHT = (269, [(359, 4), (364, 3), (368, 3), (372, 3), (376, 3),
               (380, 3), (384, 3), (388, 3), (392, 3)])
MID = (291, [(200, 3), (204, 3), (208, 3), (212, 3), (216, 3),
             (220, 3), (224, 3), (228, 3), (232, 3)])

FONT = {  # the glyphs this file needs, as read off the image
    "G": ["###.", "#...", "#.##", "#..#", "####"],
    "0": ["###", "#.#", "#.#", "#.#", "###"],
    "A": ["###", "#.#", "###", "#.#", "#.#"],
    "B": ["##.", "#.#", "##.", "#.#", "##."],
    "C": ["###", "#..", "#..", "#..", "###"],
    "D": ["##.", "#.#", "#.#", "#.#", "##."],
    "F": ["###", "#..", "###", "#..", "#.."],
    "K": ["#.#", "#.#", "##.", "#.#", "#.#"],
    "b": ["#..", "#..", "###", "#.#", "###"],
    "c": ["...", "...", "###", "#..", "###"],
    "d": ["...", "..#", "###", "#.#", "###"],
    "f": [".##", ".#.", "###", ".#.", ".#."],
    "g": ["...", "...", "###", "#.#", "###"],   # x-height part; tail at row 5
    "-": ["...", "...", "###", "...", "..."],
}


def mask(path):
    a = np.asarray(Image.open(path).convert("RGB")).astype(int)
    return a, (a[:, :, 1] >= 219) & (a[:, :, 2] >= 181)


def box(m, x, y0, w):
    return ["".join("#" if m[y0 + r, x + c] else "." for c in range(w)) for r in range(5)]


def identify(bits):
    """Every font glyph whose lit pixels are all present, the most specific one
    first. Noise only adds pixels, so a glyph that misses one of its own is
    excluded outright; among those that survive, the glyph with the most lit
    pixels is the reading, since the sparser ones are its subsets."""
    out = []
    for ch, tpl in FONT.items():
        if len(tpl[0]) != len(bits[0]):
            continue
        on = [(r, c) for r in range(5) for c in range(len(tpl[0])) if tpl[r][c] == "#"]
        if all(bits[r][c] == "#" for r, c in on):
            out.append((len(on), ch))
    return [ch for _, ch in sorted(out, reverse=True)]


def read(a, m, y0, glyphs, label):
    print(f"\n{label}: glyph boxes at y {y0}..{y0 + 4}")
    word = []
    for x, w in glyphs:
        bits = box(m, x, y0, w)
        cand = identify(bits)
        word.append(cand[0] if cand else "?")
        print(f"  x={x:3d} w={w}  {' '.join(bits)}   -> {''.join(cand) or '?'}")
    print(f"  reading: {''.join(word)}")
    return "".join(word)


def main(path):
    a, m = mask(path)
    print(f"{path}: lit pixels {m.sum()}, noise density around the text "
          f"{m[264:300, 190:412].mean():.2f}")
    read(a, m, *RIGHT, label="first string, drawn beside 1,4")
    read(a, m, *MID, label="second string, drawn beside 3,0")

    print("\nthe two pixels that decide D against 0 in the second string:")
    for p in [(206, 291), (206, 295)]:
        print(f"  pixel {p} = {tuple(a[p[1], p[0]])}  "
              f"(bare sand; drawn text is ~(230,221,183))")
    print("the same positions in the first string's closed box:")
    for p in [(366, 269), (366, 273)]:
        print(f"  pixel {p} = {tuple(a[p[1], p[0]])}  (drawn text)")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
