"""Candidate spaces for segments 3 (wasd 8 + ship 24) and 4 (scramble 15 + sky 17).

The point of these two segments for the fast sweeper is that one half of each is
small, so the other half can be an enormous phrase space:

  * segment 3 left `wasd` is 8 characters. Pinned to the handful of motivated
    readings (clue 2 says "directions should be spelled"; cell (5,6) = "5 left"
    = `fiveleft`), the `ship` side can be free English of 24 characters.
  * segment 4 left `scramble` is 15 characters and, by the decoded clue 2, is the
    four directions spelled in some order (24 of them). So the `sky` side can be
    free English of 17 characters.

The two known-good-looking fragments of the hunt are English (`writemysongsabout`,
`enterthenight`), so free English phrase space is the gap the published sweeps,
which used track-letter and direction spaces, never covered.

Writes the small pinned sides here; the large phrase sides are streamed straight
from the word lists by ptgbrute, so they are not materialised.
"""
import os
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
os.makedirs(OUT, exist_ok=True)


def write(path, items):
    items = sorted({i for i in items})
    with open(path, "w") as f:
        f.write("\n".join(items) + "\n")
    return len(items)


# ----------------------------------------------------------------- wasd (8)
# cell (5,6) is "5 left"; clue 2 says spell directions. Also the structural
# digit readings the community derived, and the entry-walk direction words.
WASD = [
    "fiveleft", "leftfive", "fivewest", "westfive",     # (5,6) spelled
    "53214124",                                         # the 8 outside cells
    "19463143",                                         # the entry walk digits
    "sdwawdsa", "senwnesw", "drulurdl",                 # entry walk letters
    "wasdwasd", "leftleft",
]
WASD = [w for w in WASD if len(w) == 8]
write(os.path.join(OUT, "wasd_pinned.txt"), WASD)

# ----------------------------------------------------------------- scramble (15)
import itertools
SCRAMBLE = {"".join(p) for p in itertools.permutations(["up", "down", "left", "right"])}
SCRAMBLE = {s for s in SCRAMBLE if len(s) == 15}
write(os.path.join(OUT, "scramble_dirs.txt"), SCRAMBLE)

# ----------------------------------------------------------------- ship (24) fixed
# The montage is the Titanic chart-room scene: Ismay | deck plan | Andrews.
# Deck labels read off the hidden plan (SHELTER DECK C, SALOON DECK D,
# UPPER DECK E, MIDDLE DECK F). The plate reads SIMOISIAYSC.
DECKS = ["shelter", "saloon", "upper", "middle", "lower", "boat", "promenade",
         "orlop", "tank", "bridge", "poop", "forecastle", "well"]
LETTERS = list("cdefg")
SHIP_FIXED = {
    "thefirstfourcompartments", "isamathematicalcertainty",
    "btscssimoisiayscaswiiamc", "sheltersaloonuppermiddle",
    "shelterdecksaloondeckde", "iknowaninthwhenneedihave",
    "shelterdecksaloondeckcd", "fromthismomentwewillfound",
    "thevastfrigidoceanmaker0", "thegreatundertakerocean0",
}
# deck + letter forms that reach 24, e.g. shelterc saloond upperee middlef...
for combo in itertools.permutations(DECKS, 3):
    s = "".join(combo)
    if len(s) == 24:
        SHIP_FIXED.add(s)
for d1 in DECKS:
    for d2 in DECKS:
        for l1 in LETTERS:
            for l2 in LETTERS:
                s = f"{d1}deck{l1}{d2}deck{l2}"
                if len(s) == 24:
                    SHIP_FIXED.add(s)
SHIP_FIXED = {s for s in SHIP_FIXED if len(s) == 24}
write(os.path.join(OUT, "ship_fixed.txt"), SHIP_FIXED)

# ----------------------------------------------------------------- sky (17) fixed
SKY_FIXED = {
    "writemysongsabout", "58112171456182114", "enterthenightmare",
    "exitlightenternig", "thegreatadventure", "stilliwritemysong",
    "enterthenightfall", "enterthenighttime",
}
SKY_FIXED = {s for s in SKY_FIXED if len(s) == 17}
write(os.path.join(OUT, "sky_fixed.txt"), SKY_FIXED)

if __name__ == "__main__":
    print("wasd_pinned", len(WASD), WASD)
    print("scramble_dirs", len(SCRAMBLE))
    print("ship_fixed", len(SHIP_FIXED))
    print("sky_fixed", len(SKY_FIXED))
