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

CHESS = (["Ng5Bd4Qb3Kc2", "re8ra7kb7nf6", "Kc2Qb3Bd4Ng5", "nf6kb7ra7re8",
          "ng5bd4qb3kc2", "c7f7b6d6g6c3"]
         if os.environ.get("PTG_ALPHA") == "digits"
         else ["Ng5Bd4Qb3Kc2", "re8ra7kb7nf6"])
NUMS = ["12772", "5210", "12061"]
# PTG_ALPHA=digits runs the icons as digits (track numbers), 10^6 per layout;
# the default runs them as letters, 26^6 per layout.
ALPHA = ("0123456789" if os.environ.get("PTG_ALPHA") == "digits"
         else string.ascii_lowercase)


def layouts():
    """How the two icon characters of a row sit against its digits."""
    if os.environ.get("FOCUS"):
        yield (0, 1, 2), "AB D"      # icon icon <number>, natural row order
        return
    for roworder in ((0, 1, 2), (2, 1, 0)):
        # "B D A" is the same template as "A D B" once every letter is tried
        for per in ("AB D", "D AB", "A D B"):
            yield roworder, per


def template(per, roworder):
    """The 20-character wonders string with the six icon slots left as '.'
    Returns the string and the index of each slot, in panel order."""
    out, slots = [], {}
    pos = 0
    for i in roworder:
        d = NUMS[i]
        pieces = {"AB D": [("s", 2 * i), ("s", 2 * i + 1), ("d", d)],
                  "D AB": [("d", d), ("s", 2 * i), ("s", 2 * i + 1)],
                  "A D B": [("s", 2 * i), ("d", d), ("s", 2 * i + 1)],
                  "B D A": [("s", 2 * i + 1), ("d", d), ("s", 2 * i)]}[per]
        for kind, v in pieces:
            if kind == "d":
                out.append(v)
                pos += len(v)
            else:
                out.append(".")
                slots[v] = pos
                pos += 1
    return "".join(out), [slots[k] for k in range(6)]


def build(per, roworder, chars):
    t, idx = template(per, roworder)
    b = list(t)
    for k, c in enumerate(chars):
        b[idx[k]] = c
    return "".join(b)


def work(job):
    """Poke the six free bytes straight into a 32-byte key buffer: the key
    schedule is the only unavoidable cost, so nothing else should allocate."""
    chess, per, roworder, first = job
    t, idx = template(per, roworder)
    key = bytearray(chess.encode() + t.encode())
    off = 12
    pos = [off + i for i in idx]
    letters = [c.encode() for c in ALPHA]
    # CBC on a single block is AES_dec(ct) XOR IV, so run ECB and compare the
    # tail against the padding pre-XORed with the IV: one less wrapper per key.
    want = bytes(a ^ b for a, b in zip(PAD, IV[8:]))
    new, mode, ct = AES.new, AES.MODE_ECB, CT
    key[pos[0]] = ord(first)
    hits, n = [], 0
    p1, p2, p3, p4, p5 = pos[1], pos[2], pos[3], pos[4], pos[5]
    for c1 in letters:
        key[p1] = c1[0]
        for c2 in letters:
            key[p2] = c2[0]
            for c3 in letters:
                key[p3] = c3[0]
                for c4 in letters:
                    key[p4] = c4[0]
                    for c5 in letters:
                        key[p5] = c5[0]
                        n += 1
                        if new(bytes(key), mode).decrypt(ct)[8:] == want:
                            hits.append((chess, bytes(key)[12:].decode()))
    return hits, n


def main():
    if not ptgkit.selftest():
        sys.exit("oracle selftest failed")
    jobs = [(c, per, ro, f)
            for c in CHESS
            for ro, per in layouts()
            for f in ALPHA]
    print(f"{len(CHESS)} chess readings x {len(list(layouts()))} layouts "
          f"x {len(ALPHA)}^6 = "
          f"{len(CHESS) * len(list(layouts())) * len(ALPHA) ** 6:,} pairs")
    print("templates:", [template(per, ro)[0] for ro, per in layouts()][:4])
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
