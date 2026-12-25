"""Segment 1 = imagine (16) + beach (16), IV few_n_far_btween.

Why spend the budget here. Segment 1 is the only one where a whole half has
already been swept exhaustively: upstream tested `imagine` over ALL 10^8
eight-digit blocks written twice, crossed with up to 13,215 readings of the
clue 6 melody. If `imagine` really is a repeated 8-digit block then the reading
that is wrong is `beach`, and ONE new reading of it is all that is needed. So
this flips the budget: pin `imagine` to a focused list and spend everything on
`beach`.

Clue 6's poem is the whole instruction:
    "This time we change the channel / And traverse to lost dimensions /
     Here we find a pattern / That demands our full attentions /
     Our counting starts with a deer / Our pattern starts with the sun /
     Note the first fifteen you hear / Write them up and this step's done"
"a deer" = doe = do = 1, so counting is scale degrees with do as 1; "the sun" =
sol = the fifth degree, which is where the melody starts.

The first fifteen notes, measured by FFT on the author's own monophonic upload
(upstream fact 6): A#5 F#5 B5 A#5 F#5 D#5 F5 C#5 B4 C#5 A#4 A#5 F#5 B5 A#5.
In D# minor that is 5 3 6 5 3 1 2 7 6 7 5 5 3 6 5 -- fifteen symbols for a
sixteen-character answer, so exactly one note costs two characters.

Both key orders are tried. Segment 1 is the only segment whose two halves are
the same length, so the order of the concatenation is not pinned by the
lengths; it is pinned instead by the author's own clues.sheet, which gives
imagine bytes 0-15 and beach bytes 16-31, re-read from computer_screen.jpg in
this session. Trying both costs nothing and closes the question.

Result as of 2026-12-21: 27,427,796 ordered pairs, 0 matches.
"""
import os
import string
import sys
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from Crypto.Cipher import AES                      # noqa: E402
import ptgkit                                      # noqa: E402

IV, CT, PAD = ptgkit.SEGMENTS[1][1], ptgkit.CT[1], ptgkit.PAD

NOTES = ["A#5", "F#5", "B5", "A#5", "F#5", "D#5", "F5", "C#5",
         "B4", "C#5", "A#4", "A#5", "F#5", "B5", "A#5"]
PC = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6,
      "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}
LETTER = {k: k[0].lower() for k in PC}
SOLFEGE = "drmfslt"                      # do re mi fa sol la ti
MAJOR, MINOR = [0, 2, 4, 5, 7, 9, 11], [0, 2, 3, 5, 7, 8, 10]
PITCHES = [(PC[n[:-1]], int(n[-1]), n[:-1]) for n in NOTES]

CHARSET = string.digits + string.ascii_lowercase + "#b-_.,'/|+*^~!?()[]{}=<>"
MODS = "#b-_'+*^0123456789"


def bases():
    """Fifteen-symbol readings of the melody, from several schemes."""
    seen = set()

    def add(seq):
        s = "".join(seq)
        if len(s) == 15 and s not in seen:
            seen.add(s)
            return [s]
        return []

    out = []
    for tonic in range(12):
        for scale in (MAJOR, MINOR):
            for b in (0, 1):
                rels = [(pc - tonic) % 12 for pc, _o, _n in PITCHES]
                if any(r not in scale for r in rels):
                    continue
                d = [scale.index(r) + b for r in rels]
                if any(x > 9 for x in d):
                    continue
                digits = [str(x) for x in d]
                out += add(digits) + add(digits[::-1]) + add(sorted(digits))
                solf = [SOLFEGE[(x - b) % 7] for x in d]
                out += add(solf) + add(solf[::-1])
    letters = [LETTER[n] for _p, _o, n in PITCHES]
    out += add(letters) + add(letters[::-1]) + add(sorted(letters))
    semis = [p + 12 * o for p, o, _ in PITCHES]
    for mod in (10, 12):
        out += add([str((s - semis[0]) % mod % 10) for s in semis])
    out += add(["0"] + [str(abs(semis[i] - semis[i - 1]) % 10) for i in range(1, 15)])
    return out


def variants(s):
    for i in range(16):
        for c in CHARSET:
            yield s[:i] + c + s[i:]
    for i in range(15):
        for m in MODS:
            yield s[:i + 1] + m + s[i + 1:]


def imagines():
    """`19410712` is 7 December 1941 with day and month swapped; "the infamous
    way" is the American order. Dates of the taken life (Lennon, 8 Dec 1980)
    and "that number of years past that fateful day" are included."""
    out = []
    dates = ["12071941", "07121941", "19411207", "19410712", "41120719",
             "12081980", "08121980", "19801208", "19800812",
             "10091940", "09101940", "19401009", "12071980", "12081941"]
    for a in dates:
        for b in dates:
            out.append(a + b)
    for n in range(0, 120):
        y = 1941 + n
        for f in (f"1207{y}", f"0712{y}", f"{y}1207", f"{y}0712"):
            out.append(f + f)
    return sorted({x for x in out if len(x) == 16})


def work(args):
    ims, bs = args
    new, hits = AES.new, []
    for b in bs:
        bb = b.encode()
        for im in ims:
            if new(im + bb, AES.MODE_CBC, IV).decrypt(CT)[8:] == PAD:
                hits.append(("imagine+beach", im.decode(), b))
            if new(bb + im, AES.MODE_CBC, IV).decrypt(CT)[8:] == PAD:
                hits.append(("beach+imagine", im.decode(), b))
    return hits, len(bs) * len(ims) * 2


def main():
    if not ptgkit.selftest():
        sys.exit("oracle selftest failed")
    base = bases()
    print(f"{len(base)} fifteen-symbol readings of the melody, e.g. {base[:3]}")
    beach = sorted({v.lower() for s in base for v in variants(s) if len(v) == 16})
    ims = [x.encode() for x in imagines()]
    print(f"{len(beach):,} beach readings x {len(ims)} imagine candidates x 2 orders "
          f"= {len(beach) * len(ims) * 2:,} pairs")
    n = max(1, (os.cpu_count() or 4) - 1)
    step = max(1, len(beach) // (n * 8))
    jobs = [(ims, beach[i:i + step]) for i in range(0, len(beach), step)]
    tot, hits = 0, []
    with Pool(n) as p:
        for h, c in p.imap_unordered(work, jobs):
            tot += c
            hits += h
            for x in h:
                print("*** MATCH", x)
    print(f"tested {tot:,} pairs, {len(hits)} matches")


if __name__ == "__main__":
    main()
