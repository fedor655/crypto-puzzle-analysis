"""Segment 2 = chess (12, the only answer that keeps its case) + wonders (20).

Clue 4's board, read square by square from clue4_chess.jpg in this session:

    black  Re8 Ra7 Kb7 Pc7 Pf7 Pb6 Pd6 Nf6 Pg6
    white  Ng5 Bd4 Qb3 Pc3 Kc2
    FEN    4r3/rkp2p2/1p1p1np1/6N1/3B4/1QP5/2K5/8

Fourteen pieces for a twelve-character answer, and the black king on b7, both
as the upstream repository reports. Its poem:

    "A period of madness / From a symbol that's flown /
     Order in the court / From the front lines to the throne"

"Order in the court ... from the front lines to the throne" is an ordering
instruction: pawns first, king last. Clue 4 is the one answer that is not
lowercased, which fits FEN, where capitals are White.

Clue 5's poem carries an arithmetic hint nobody has spent:

    "Charting the eight wonders / A thousand maps drawn with blood /
     A bit of help from each line / To shelter my ship on the flood ..."

"A thousand maps drawn with blood" is the vinculum, drawn in red: the three
numerals are 12772, 5210 and 12061, which is 14 digits. "A bit of help from
each line" says each line also gives BITS, and every row of the panel carries
two pennants. 14 digits + 6 pennant bits = 20 characters, exactly the length of
`wonders`. Each pennant carries two independent binary facts, its direction and
which half of it is filled in:

    row 1   pennant A points down, right half filled   pennant B points right, top half filled
    row 2   pennant A points up,   left half filled    pennant B points left,  bottom half filled
    row 3   pennant A points up,   left half filled    pennant B points right, top half filled

This sweeps every arrangement of those bits with the digits against a broad
family of chess readings.
"""
import itertools
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ptgkit  # noqa: E402

# ---------------------------------------------------------------- clue 4
BOARD = [("r", "e8"), ("r", "a7"), ("k", "b7"), ("p", "c7"), ("p", "f7"),
         ("p", "b6"), ("p", "d6"), ("n", "f6"), ("p", "g6"),
         ("N", "g5"), ("B", "d4"), ("Q", "b3"), ("P", "c3"), ("K", "c2")]
assert len(BOARD) == 14

# piece letters by language; index order is K Q R B N P
NOTATIONS = {
    "en": "KQRBNP", "fr": "RDTFCP", "de": "KDTLSB",
    "es": "RDTACP", "it": "RDTACP", "nl": "KDTLPO",
}
ORDER_RANK = {"P": 0, "N": 1, "B": 2, "R": 3, "Q": 4, "K": 5}


def letter(piece, notation, case):
    base = NOTATIONS[notation]["KQRBNP".index(piece.upper())]
    if case == "fen":
        return base.upper() if piece.isupper() else base.lower()
    if case == "inv":
        return base.lower() if piece.isupper() else base.upper()
    return base.upper() if case == "up" else base.lower()


def orderings():
    """Ways to put the fourteen pieces in a row."""
    def sq(p):
        return (p[1][0], p[1][1])
    yield "type asc", sorted(BOARD, key=lambda p: (ORDER_RANK[p[0].upper()], sq(p)))
    yield "type desc", sorted(BOARD, key=lambda p: (-ORDER_RANK[p[0].upper()], sq(p)))
    yield "type asc, white first", sorted(
        BOARD, key=lambda p: (ORDER_RANK[p[0].upper()], not p[0].isupper(), sq(p)))
    yield "type asc, black first", sorted(
        BOARD, key=lambda p: (ORDER_RANK[p[0].upper()], p[0].isupper(), sq(p)))
    yield "board a8-h1", sorted(BOARD, key=lambda p: (-int(p[1][1]), p[1][0]))
    yield "board a1-h8", sorted(BOARD, key=lambda p: (int(p[1][1]), p[1][0]))
    yield "rank then file", sorted(BOARD, key=lambda p: (int(p[1][1]), p[1][0]))
    yield "file then rank", sorted(BOARD, key=lambda p: (p[1][0], int(p[1][1])))


def algebraic_candidates():
    """Twelve characters is also four pieces in algebraic notation, letter plus
    square. The reading the poem points straight at is White's four non-pawn
    pieces taken from the front line back to the throne, g5 d4 b3 c2:
        Ng5Bd4Qb3Kc2
    Black's four non-pawn pieces give another twelve, re8ra7kb7nf6. Both are
    covered here, inside every 4-piece subset."""
    out = set()
    for sub in itertools.combinations(BOARD, 4):
        for perm in itertools.permutations(sub):
            for notation in ("en", "fr", "de"):
                for case in ("fen", "up", "low"):
                    s = "".join(letter(p, notation, case) + sq for p, sq in perm)
                    if len(s) == 12:
                        out.add(s)
    return out


def square_candidates():
    """Six squares, two characters each, is twelve as well; there are exactly
    six pawns, which is what "the front lines" names."""
    out = set()
    pawns = [sq for p, sq in BOARD if p.upper() == "P"]
    for perm in itertools.permutations(pawns):
        out.add("".join(perm))
        out.add("".join(sq[1] + sq[0] for sq in perm))
    return out


def chess_candidates():
    out = set()
    orders = list(orderings())
    drops = list(itertools.combinations(range(14), 2))
    for _oname, seq in orders:
        for notation in NOTATIONS:
            for case in ("fen", "inv", "up", "low"):
                full = [letter(p, notation, case) for p, _s in seq]
                for i, j in drops:
                    s = "".join(c for k, c in enumerate(full) if k not in (i, j))
                    if len(s) == 12:
                        out.add(s)
                        out.add(s[::-1])
    return sorted(out)


# ---------------------------------------------------------------- clue 5
NUMS = ["12772", "5210", "12061"]
# per row: (pennant A direction, A filled half, pennant B direction, B filled half)
PENNANTS = [("D", "R", "R", "T"), ("U", "L", "L", "B"), ("U", "L", "R", "T")]


def bitsets():
    """Every way of turning the six pennants into six binary digits."""
    for which in ("direction", "half"):
        for pol in (0, 1):
            rows = []
            for a_dir, a_half, b_dir, b_half in PENNANTS:
                if which == "direction":
                    va = 1 if a_dir in ("U", "R") else 0
                    vb = 1 if b_dir in ("U", "R") else 0
                else:
                    va = 1 if a_half in ("T", "R") else 0
                    vb = 1 if b_half in ("T", "R") else 0
                if pol:
                    va, vb = 1 - va, 1 - vb
                rows.append((str(va), str(vb)))
            yield f"{which} pol{pol}", rows


def unit_candidates():
    """The pennants point at the two torches, whose 64x64 textures read `km`
    and `mi`. Written out, 12772 + unit, 5210 + unit, 12061 + unit is
    5+2 + 4+2 + 5+2 = exactly 20 characters, the length `wonders` needs, for
    any assignment of the two units. As drawn, the last pennant of row 1 points
    right (mi), of row 2 left (km), of row 3 right (mi)."""
    out = set()
    for u1 in ("km", "mi"):
        for u2 in ("km", "mi"):
            for u3 in ("km", "mi"):
                us = [u1, u2, u3]
                for roworder in ((0, 1, 2), (2, 1, 0)):
                    for pos in ("suffix", "prefix"):
                        parts = []
                        for i in roworder:
                            parts.append(NUMS[i] + us[i] if pos == "suffix"
                                         else us[i] + NUMS[i])
                        s = "".join(parts)
                        if len(s) == 20:
                            out.add(s)
                            out.add(s[::-1])
                    # units all together, numbers all together
                    digs = "".join(NUMS[i] for i in roworder)
                    uu = "".join(us[i] for i in roworder)
                    for s in (digs + uu, uu + digs):
                        if len(s) == 20:
                            out.add(s)
    return sorted(out)


def wonders_candidates():
    out = set()
    for _bname, rows in bitsets():
        for roworder in ((0, 1, 2), (2, 1, 0)):
            for layout in ("bits then digits", "digits then bits",
                           "a digits b", "b digits a",
                           "all bits then all digits", "all digits then all bits"):
                parts = []
                if layout.startswith("all"):
                    bits = "".join(a + b for a, b in [rows[i] for i in roworder])
                    digs = "".join(NUMS[i] for i in roworder)
                    parts = [bits + digs] if layout.endswith("digits") else [digs + bits]
                else:
                    for i in roworder:
                        a, b = rows[i]
                        d = NUMS[i]
                        parts.append({"bits then digits": a + b + d,
                                      "digits then bits": d + a + b,
                                      "a digits b": a + d + b,
                                      "b digits a": b + d + a}[layout])
                s = "".join(parts)
                if len(s) == 20:
                    out.add(s)
                    out.add(s[::-1])
    return sorted(out)


if __name__ == "__main__":
    if not ptgkit.selftest():
        sys.exit("oracle selftest failed")
    ch = sorted(set(chess_candidates()) | algebraic_candidates() | square_candidates())
    for probe in ("Ng5Bd4Qb3Kc2", "re8ra7kb7nf6", "c7f7b6d6g6c3"):
        print(f"   probe {probe!r} present: {probe in ch}")
    wo = sorted(set(wonders_candidates()) | set(unit_candidates()))
    print(f"{len(ch):,} chess readings (12 chars, case kept)")
    print(f"{len(wo):,} wonders readings (20 chars)")
    print("   wonders samples:", wo[:4])
    rep = {}
    hits = ptgkit.sweep(2, ch, wo, rep)
    print(f"tested {rep['tested']:,} pairs, {len(hits)} matches")
    for h in hits:
        print("*** MATCH", h)
