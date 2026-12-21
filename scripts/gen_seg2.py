"""Candidate spaces for segment 2 (chess 12 + wonders 20).

chess: the position is 4r3/rkp2p2/1p1p1np1/6N1/3B4/1QP5/2K5/8, fourteen pieces.
Clue 4 is the only answer whose case survives fix_clues, which argues the answer
carries piece letters. Twelve characters divide as six two-character units or
four three-character units, so every unit encoding of the board's own pieces is
enumerated with repetition, in three case conventions. Each six-unit variant is
written as a file of 196 four-character double units, to be given to ptgbrute
three times as a product (196^3 = 14^6).

wonders: twenty characters. Two readings fit exactly and are generated in full:
  * the three numerals as digits with their wall unit, 5+2 | 4+2 | 5+2 = 20
    (the demo's `mi` torch is the only fire switched off, so km is argued);
  * the numerals as roman without the barred letter, 10 + 3 + 5 = 18, joined by
    two separators -- "a bit of help from each line" makes 01011111 = '_' out of
    the eight poem lines, lyric 1 and the author's own 0;
  * the numerals as digits plus the six drawings read as the clue-3 grid digits
    1 9 4 6 3 1 (the six triangles are the first six jumps from the entry cell
    1v, which fixes the drawings as digits), 14 + 6 = 20.

Writes everything under the directory given as argv[1].
"""
import itertools
import os
import sys

OUT = sys.argv[1] if len(sys.argv) > 1 else "."
os.makedirs(OUT, exist_ok=True)

# (piece as on the board, file, rank)
BOARD = [("r", "e", "8"), ("r", "a", "7"), ("k", "b", "7"), ("p", "c", "7"),
         ("p", "f", "7"), ("p", "b", "6"), ("p", "d", "6"), ("n", "f", "6"),
         ("p", "g", "6"), ("N", "g", "5"), ("B", "d", "4"), ("Q", "b", "3"),
         ("P", "c", "3"), ("K", "c", "2")]

CASES = {"fen": lambda p: p, "up": lambda p: p.upper(), "lo": lambda p: p.lower()}
UNIT2 = {
    "pf": lambda p, f, r, c: c(p) + f,
    "pr": lambda p, f, r, c: c(p) + r,
    "fp": lambda p, f, r, c: f + c(p),
    "rp": lambda p, f, r, c: r + c(p),
    "fr": lambda p, f, r, c: f + r,
    "rf": lambda p, f, r, c: r + f,
    "Fr": lambda p, f, r, c: f.upper() + r,
}
UNIT3 = {
    "pfr": lambda p, f, r, c: c(p) + f + r,
    "prf": lambda p, f, r, c: c(p) + r + f,
    "fpr": lambda p, f, r, c: f + c(p) + r,
    "frp": lambda p, f, r, c: f + r + c(p),
    "rfp": lambda p, f, r, c: r + f + c(p),
}


def write(path, items):
    items = sorted(set(items))
    with open(path, "w") as f:
        f.write("\n".join(items) + "\n")
    return len(items)


def gen_chess():
    d2 = os.path.join(OUT, "chess6")
    d3 = os.path.join(OUT, "chess4")
    os.makedirs(d2, exist_ok=True)
    os.makedirs(d3, exist_ok=True)
    made = []
    for enc, fn in UNIT2.items():
        for cn, c in CASES.items():
            if enc in ("fr", "rf", "Fr") and cn != "fen":
                continue                      # no piece letter, case is moot
            units = [fn(p, f, r, c) for p, f, r in BOARD]
            assert all(len(u) == 2 for u in units)
            # double units: 14^2 = 196 four-character strings
            dbl = [a + b for a in units for b in units]
            n = write(os.path.join(d2, f"{enc}_{cn}.txt"), dbl)
            made.append((f"chess6/{enc}_{cn}.txt", n, n ** 3))
    for enc, fn in UNIT3.items():
        for cn, c in CASES.items():
            units = [fn(p, f, r, c) for p, f, r in BOARD]
            assert all(len(u) == 3 for u in units)
            whole = ["".join(t) for t in itertools.product(units, repeat=4)]
            n = write(os.path.join(d3, f"{enc}_{cn}.txt"), whole)
            made.append((f"chess4/{enc}_{cn}.txt", n, n))
    # all two-square pairs, lowercase, for the complete 64^6 square sweep
    sq = [f + r for f in "abcdefgh" for r in "12345678"]
    write(os.path.join(OUT, "sq4.txt"), [a + b for a in sq for b in sq])
    made.append(("sq4.txt (x3 = 64^6)", 4096, 4096 ** 3))
    return made


ROM = ["mmdcclxxii", "ccx", "mmlxi"]
DIG = ["12772", "5210", "12061"]
DRAW = [("1", "9"), ("4", "6"), ("3", "1")]
TRI = [("s", "e"), ("n", "w"), ("n", "e")]
SEPS = list("_-.*|/+=,:;~^#@!?$%&0123456789") + list("abcdefghijklmnopqrstuvwxyz")


def gen_wonders():
    small, full = set(), set()
    for order in itertools.permutations(range(3)):
        rom = [ROM[i] for i in order]
        dig = [DIG[i] for i in order]
        dra = [DRAW[i] for i in order]
        tri = [TRI[i] for i in order]
        body = "".join(rom)
        for a in SEPS:
            small.add(rom[0] + a + rom[1] + a + rom[2])
            for b in SEPS:
                for s in (rom[0] + a + rom[1] + b + rom[2],
                          a + rom[0] + rom[1] + rom[2] + b,
                          a + b + body, body + a + b, a + body + b):
                    full.add(s)
        for u in ("km", "mi"):
            for s in (u + body, body + u, rom[0] + u + rom[1] + rom[2],
                      rom[0] + rom[1] + u + rom[2]):
                small.add(s); full.add(s)
        for us in itertools.product(("km", "mi"), repeat=3):
            for s in ("".join(d + u for d, u in zip(dig, us)),
                      "".join(u + d for d, u in zip(dig, us))):
                small.add(s); full.add(s)
        for pat in itertools.product(range(6), repeat=3):
            for src in (dra, tri):
                s = ""
                for k, (d, (x, y)) in enumerate(zip(dig, src)):
                    s += (x + y + d, y + x + d, d + x + y, d + y + x,
                          x + d + y, y + d + x)[pat[k]]
                small.add(s); full.add(s)
    extra = ["wetideguidenotoblood", "mmdcclxxii_ccx_mmlxi"]
    small.update(extra); full.update(extra)
    small = {s for s in small if len(s) == 20}
    full = {s for s in full if len(s) == 20}
    best = sorted({
        "12772km5210km12061km", "12772mi5210km12061mi", "12772km5210mi12061km",
        "12772mi5210mi12061mi", "mmdcclxxii_ccx_mmlxi", "mmdcclxxiiccxmmlxikm",
        "kmmmdcclxxiiccxmmlxi", "mmdcclxxiiccxmmlximi", "mimmdcclxxiiccxmmlxi",
        "19127724652103112061", "12772195210461206131", "12772915210641206113",
        "91127726452101312061", "wetideguidenotoblood", "mmlxi_ccx_mmdcclxxii",
        "12061km5210km12772km",
    })
    return (write(os.path.join(OUT, "wonders_small.txt"), small),
            write(os.path.join(OUT, "wonders_full.txt"), full),
            write(os.path.join(OUT, "wonders_best.txt"), best))


if __name__ == "__main__":
    for name, n, total in gen_chess():
        print(f"  {name:28s} {n:7d} entries -> {total:,} chess strings")
    s, f, b = gen_wonders()
    print(f"  wonders_small {s}, wonders_full {f}, wonders_best {b}")
