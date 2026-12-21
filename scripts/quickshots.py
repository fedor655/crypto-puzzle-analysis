"""The cheap shots: pairs that the published sweeps plausibly never crossed.

Every candidate here is motivated by a reading, not by coverage. The point of
the file is that each of these is one AES call, so there is no excuse for not
having tried it.

Run: python scripts/quickshots.py
"""
import itertools
import sys
import os

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ptgkit import test_pair, selftest, SEGMENTS

# ---------------------------------------------------------------- clue 4 chess
# Position: black Re8 Ra7 Kb7 pc7 pf7 pb6 pd6 Nf6, white Ng5 Bd4 Qb3 Pc3 Kc2.
# The grey hand-drawn line on the lossless texture splits the board; the six
# pieces outside it are exactly one of each kind:
#   pawn b6, knight g5, bishop d4, rook a7, queen b3, king b7
# "Order in the court / From the front lines to the throne" orders them
# pawn -> king. Clue 4 is the only answer whose case survives fix_clues, which
# argues the answer carries piece letters, FEN-cased (white upper, black lower).
SIX = [("p", "b", "6"), ("N", "g", "5"), ("B", "d", "4"),
       ("r", "a", "7"), ("Q", "b", "3"), ("k", "b", "7")]
# the four non-combat white pieces, front line to throne
FOUR_W = [("N", "g", "5"), ("B", "d", "4"), ("Q", "b", "3"), ("K", "c", "2")]
FOUR_B = [("r", "e", "8"), ("r", "a", "7"), ("k", "b", "7"), ("n", "f", "6")]


def chess_candidates():
    out = []
    for six in (SIX, SIX[::-1]):
        sq = "".join(f + r for _, f, r in six)                  # b6g5d4a7b3b7
        out += [sq, sq.upper()]
        # colour-cased squares: white piece -> upper square
        out.append("".join((f + r).upper() if p.isupper() else f + r
                           for p, f, r in six))
        for case in ("keep", "upper", "lower"):
            def c(p):
                return p if case == "keep" else (p.upper() if case == "upper" else p.lower())
            out.append("".join(c(p) + f for p, f, _ in six))     # pbNgBdraQbkb
            out.append("".join(c(p) + r for p, _, r in six))     # p6N5B4r7Q3k7
            out.append("".join(f + c(p) for p, f, _ in six))
            out.append("".join(r + c(p) for p, _, r in six))
    for four in (FOUR_W, FOUR_B, FOUR_W[::-1], FOUR_B[::-1]):
        for case in ("keep", "upper", "lower"):
            def c(p):
                return p if case == "keep" else (p.upper() if case == "upper" else p.lower())
            out.append("".join(c(p) + f + r for p, f, r in four))   # Ng5Bd4Qb3Kc2
            out.append("".join(f + r + c(p) for p, f, r in four))
    # poem piece-per-line reading and the forced mate line
    out += ["Qb3Bd4Ng5Pc3", "Pc3Ng5Bd4Qb3", "qb3bd4ng5pc3",
            "b3b6b7a8b6a7", "B3B6B7A8B6A7", "Qxb6Ka8Qxa7", "QXB6KA8QXA7"]
    return sorted({s for s in out if len(s) == 12})


# -------------------------------------------------------------- clue 5 wonders
# "A thousand maps drawn with blood": the vinculum is the red bar, so the three
# numerals are 12,772 / 5,210 / 12,061. Dropping the barred letter leaves
# mmdcclxxii / ccx / mmlxi = 18 characters, two short of the 20 wonders needs.
# "A bit of help from each line": the eight poem lines, lyric = 1 and the
# author's own = 0, give 01011111 = 0x5f = '_', which is exactly a separator.
ROM = ["mmdcclxxii", "ccx", "mmlxi"]
DIG = ["12772", "5210", "12061"]
# the six drawings stand for grid digits (clue 5 -> clue 3 link): ghost 1,
# hill 9 / anchor 4, three heads 6 / horned head 3, star?star 1
DRAW = [("1", "9"), ("4", "6"), ("3", "1")]
TRI = [("s", "e"), ("n", "w"), ("n", "e")]          # the triangles as compass
SEPS = list("_-.*|/+=,:;~^#@!?$%&0123456789abcdefghijklmnopqrstuvwxyz") + [" "]


def wonders_candidates():
    out = set()
    for order in itertools.permutations(range(3)):
        rom = [ROM[i] for i in order]
        dig = [DIG[i] for i in order]
        dra = [DRAW[i] for i in order]
        tri = [TRI[i] for i in order]
        # 18 roman characters plus two separator characters, every placement
        body = "".join(rom)
        for a in SEPS:
            for b in SEPS:
                out.add(rom[0] + a + rom[1] + b + rom[2])
                out.add(a + rom[0] + rom[1] + rom[2] + b)
                out.add(a + b + body)
                out.add(body + a + b)
                out.add(a + body + b)
        # 18 roman plus a wall unit
        for u in ("km", "mi"):
            out.add(u + body)
            out.add(body + u)
            out.add(rom[0] + u + rom[1] + rom[2])
            out.add(rom[0] + rom[1] + u + rom[2])
        # 14 digits plus the three units (5+2 | 4+2 | 5+2 = 20)
        for us in itertools.product(("km", "mi"), repeat=3):
            out.add("".join(d + u for d, u in zip(dig, us)))
            out.add("".join(u + d for d, u in zip(dig, us)))
        # 14 digits plus the six drawing digits, every per-row arrangement
        for pat in itertools.product(range(6), repeat=3):
            s = ""
            for k, (d, (x, y)) in enumerate(zip(dig, dra)):
                p = pat[k]
                s += (x + y + d, y + x + d, d + x + y, d + y + x,
                      x + d + y, y + d + x)[p]
            out.add(s)
        # the same with the triangles as letters
        for pat in itertools.product(range(6), repeat=3):
            s = ""
            for k, (d, (x, y)) in enumerate(zip(dig, tri)):
                p = pat[k]
                s += (x + y + d, y + x + d, d + x + y, d + y + x,
                      x + d + y, y + d + x)[p]
            out.add(s)
    return sorted(s for s in out if len(s.replace(" ", "")) == 20)


# -------------------------------------------------- clue 2 scramble, clue 8 sky
DIRS4 = ["up", "down", "left", "right"]


def scramble_candidates():
    out = {"".join(p) for p in itertools.permutations(DIRS4)}
    out |= {"".join(p) for p in itertools.permutations(["north", "south", "east", "west"])
            if len("".join(p)) == 15}
    out |= {"thatdreamofmine", "enterthenight00"}
    return sorted(s for s in out if len(s) == 15)


def sky_candidates():
    """17 characters. The sand points at one Ghost Love Score line; the tower's
    worked examples point at Exit Light, whose own lyric is 'exit light, enter
    night'."""
    out = {
        "writemysongsabout", "thatdreamofminest", "stilliwritemysong",
        "thegreatadventure", "enterthenightmare", "exitlightenternig",
        "58112171456182114", "enterthenightfall",
        "takemyhandwereoff", "offtoneverneverla", "neverneverlandexi",
        "exitlightenternight"[:17], "enterthenightxxxx",
    }
    # the 13 letters of the tower sheet plus four, and the 17-digit readings
    base = "enterthenight"
    for tail in ("mare", "fall", "time", "sky1", "0000", "1234"):
        out.add(base + tail)
    return sorted(s for s in out if len(s) == 17)


def run(seg, lefts, rights, label):
    n = 0
    hits = []
    for a in lefts:
        for b in rights:
            n += 1
            if test_pair(seg, a, b):
                hits.append((a, b))
    print(f"[seg {seg}] {label}: {len(lefts)} x {len(rights)} = {n:,} pairs, "
          f"{len(hits)} hits")
    for h in hits:
        print("   *** HIT ***", h)
    return hits


if __name__ == "__main__":
    assert selftest()
    ch, wo = chess_candidates(), wonders_candidates()
    print(f"chess forms {len(ch)}, wonders forms {len(wo)}")
    print("  sample chess:", ch[:6])
    print("  sample wonders:", wo[:4])
    hits = run(2, ch, wo, "chess x wonders (roman/units/drawing digits)")
    sc, sk = scramble_candidates(), sky_candidates()
    hits += run(4, sc, sk, "spelled directions x sky readings")
    print("TOTAL HITS:", len(hits))
