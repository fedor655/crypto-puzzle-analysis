"""Segment 2, exhaustive over the six clue 5 pictograms.

Clue 5's panel is three rows of [icon] [pennant] [icon] [pennant], each row
ending in a Roman numeral written with a vinculum ("a thousand maps drawn with
blood"): 12772, 5210, 12061. That is 14 digits, and `wonders` is 20
characters. Six icons at one character each closes the gap exactly:

    icon icon 12772 | icon icon 5210 | icon icon 12061   = 7 + 6 + 7 = 20

Upstream's own note on this lead is that it "needs a person who recognises the
drawings". It does not: with the other half of the lock pinned, the six
characters can simply be exhausted. 26^6 = 308,915,776 per layout, which is
minutes per layout on a desktop, so no identification of the icons is needed at
all -- if this is the shape of the answer, the sweep finds it.

The other half is pinned to the reading clue 4's poem points straight at.
"Order in the court / From the front lines to the throne" taken literally over
White's four non-pawn pieces gives g5, d4, b3, c2 -- ranks 5, 4, 3, 2, front to
back -- which is Ng5Bd4Qb3Kc2, twelve characters, and clue 4 is the one answer
whose case is kept. Black's four non-pawn pieces give re8ra7kb7nf6.
"""
import itertools
import os
import string
import sys
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from Crypto.Cipher import AES  # noqa: E402
import ptgkit                  # noqa: E402

IV, CT, PAD = ptgkit.SEGMENTS[2][1], ptgkit.CT[2], ptgkit.PAD

CHESS = ["Ng5Bd4Qb3Kc2", "re8ra7kb7nf6"]
NUMS = ["12772", "5210", "12061"]
ALPHA = string.ascii_lowercase


def layouts():
    """How the two icon characters of a row sit against its digits."""
    for roworder in ((0, 1, 2), (2, 1, 0)):
        for per in ("AB D", "D AB"):
            yield roworder, per


def build(per, roworder, chars):
    """chars is six characters, two per row in panel order."""
    out = []
    for n, i in enumerate(roworder):
        a, b = chars[2 * i], chars[2 * i + 1]
        d = NUMS[i]
        out.append(a + b + d if per == "AB D" else d + a + b)
    return "".join(out)


def work(job):
    chess, per, roworder, first = job
    key0 = chess.encode()
    new = AES.new
    hits = []
    n = 0
    for rest in itertools.product(ALPHA, repeat=5):
        chars = (first,) + rest
        w = build(per, roworder, chars)
        n += 1
        if new(key0 + w.encode(), AES.MODE_CBC, IV).decrypt(CT)[8:] == PAD:
            hits.append((chess, w))
    return hits, n


def main():
    if not ptgkit.selftest():
        sys.exit("oracle selftest failed")
    jobs = [(c, per, ro, f)
            for c in CHESS
            for ro, per in layouts()
            for f in ALPHA]
    print(f"{len(CHESS)} chess readings x {len(list(layouts()))} layouts "
          f"x 26^6 = {len(CHESS) * len(list(layouts())) * 26 ** 6:,} pairs")
    print("sample wonders:", build("AB D", (0, 1, 2), "abcdef"))
    nproc = max(1, (os.cpu_count() or 4) - 1)
    tot, hits = 0, []
    with Pool(nproc) as p:
        for h, n in p.imap_unordered(work, jobs):
            tot += n
            hits += h
            for x in h:
                print("*** MATCH", x, flush=True)
            if tot % 100_000_000 < 26 ** 5:
                print(f"   {tot:,} tested", flush=True)
    print(f"tested {tot:,} pairs, {len(hits)} matches")


if __name__ == "__main__":
    main()
