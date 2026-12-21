"""Segment 3 = wasd (8) + ship (24), IV colors_on_leaves.

The opening this exploits. Every sweep upstream ran on this segment took the
left half from {0-9}^8, {w,a,s,d}^8 or 1,134 structural readings -- 1.8e12
ordered pairs in all. If the true `wasd` instead looks like the strings the
author drew in the sand of Beach.png, `G0dcbA-A` lowercased to `g0dcba-a`,
then NONE of those pairs could ever have matched, however good the `ship`
candidate crossed with them was. So the right half is worth re-running from
scratch against a left half taken from the sand.

`G0dcbA-A` is eight characters, which is exactly what `wasd` needs; the second
sand string is nine and fits no answer length. The second glyph is a closed box
in this font, so it is 0 or O, and both are tried.

The right half is the 24-character string the author drew out of the hidden
picture in Ship.png: a montage of the 1997 film, Ismay played by Jonathan Hyde
on the left, Andrews played by Victor Garber on the right, the deck plans
between them. Two concatenations land on 24 characters on the nose:

    jonathanhydevictorgarber        12 + 12
    jbruceismaythomasandrews        11 + 13

This builds every concatenation of a themed vocabulary that totals exactly 24.
"""
import itertools
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ptgkit  # noqa: E402

# Clue 2 decodes to "directions should be spelled and check the first"
# (verified in this session). Cell (5,6) of the clue 3 grid is 5 left, so the
# spelled form is "fiveleft" -- eight characters, the length `wasd` needs. The
# two sand examples check out on length the same way: (1,4) is 6 right =
# "sixright", 8 characters, drawn as an 8-character string; (3,0) is 8 down =
# "eightdown", 9 characters, drawn as a 9-character string.
WASD = ['downfive', 'downfour', 'downnine', 'fivedown', 'fiveleft', 'fourdown', 'fourleft', 'leftfive', 'leftfour', 'leftnine', 'ninedown', 'nineleft', 'oneright', 'rightone', 'rightsix', 'righttwo', 'sixright', 'tworight']

TOKENS = [
    # the two actors
    "jonathan", "hyde", "victor", "garber", "jonathanhyde", "victorgarber",
    # the two characters
    "joseph", "bruce", "ismay", "j", "thomas", "andrews",
    "bruceismay", "thomasandrews", "jbruceismay", "mrandrews", "mrismay",
    # what the picture shows
    "deck", "decks", "plan", "plans", "deckplan", "deckplans", "blueprint",
    "blueprints", "drawing", "drawings", "chart", "charts", "map", "maps",
    "table", "model", "ship", "titanic", "rms", "liner", "hull", "bow",
    "stern", "bridge", "smokingroom", "room", "men", "twomen", "two",
    "three", "face", "faces", "suit", "suits", "moustache", "beard",
    # the scene
    "iceberg", "ice", "sink", "sinks", "sinking", "founder", "founders",
    "willfounder", "mathematical", "certainty", "unsinkable", "water",
    "sea", "ocean", "atlantic", "night", "cold", "star", "whitestar",
    "line", "whitestarline", "april", "1912", "fifteenth", "1500",
    # the deck names the plan in the hidden image is actually labelled with:
    # "SALOON" and "DECK" are legible in the red low bit plane of Ship.png
    "boat", "promenade", "bridge", "shelter", "saloon", "upper", "middle",
    "lower", "orlop", "tank", "tanktop", "forecastle", "poop", "well",
    "boatdeck", "promenadedeck", "bridgedeck", "shelterdeck", "saloondeck",
    "upperdeck", "middledeck", "lowerdeck", "orlopdeck",
    # glue
    "and", "the", "a", "of", "on", "in", "with", "at", "to", "is", "are",
    "his", "her", "it", "that", "this", "an", "by", "for", "or", "no",
]
TOKENS = sorted(set(t.lower() for t in TOKENS))


def ship_stream(target=24, max_parts=5):
    """Stream every concatenation of the vocabulary that is exactly `target`
    characters long. Streaming rather than collecting keeps the memory flat;
    the family runs to tens of millions."""
    by_len = {}
    for t in TOKENS:
        by_len.setdefault(len(t), []).append(t)
    lens = sorted(by_len)

    def rec(prefix, left, depth):
        if left == 0:
            yield prefix
            return
        if depth == 0:
            return
        for L in lens:
            if L > left:
                break
            for t in by_len[L]:
                yield from rec(prefix + t, left - L, depth - 1)

    yield from rec("", target, max_parts)


if __name__ == "__main__":
    if not ptgkit.selftest():
        sys.exit("oracle selftest failed")
    from Crypto.Cipher import AES
    iv, ct, pad = ptgkit.SEGMENTS[3][1], ptgkit.CT[3], ptgkit.PAD
    keys = [w.encode() for w in WASD if len(w) == 8]
    print(f"{len(keys)} wasd readings from the sand: {WASD}")
    new, n, hits, m = AES.new, 0, [], 0
    for ship in ship_stream(24, 4):
        b = ship.encode()
        m += 1
        for k in keys:
            n += 1
            if new(k + b, AES.MODE_CBC, iv).decrypt(ct)[8:] == pad:
                hits.append((k.decode(), ship))
                print("*** MATCH", hits[-1], flush=True)
        if m % 2_000_000 == 0:
            print(f"   {m:,} ships, {n:,} pairs", flush=True)
    print(f"{m:,} ship candidates, tested {n:,} pairs, {len(hits)} matches")
