"""Does any simple traversal of the clue 3 grid produce the two sand strings?

    (1,4) -> G0dcbA-A-        (3,0) -> BDfgFK-FC        (5,6) -> ?

The alphabet is never guessed. For a candidate rule each example becomes a
sequence of ITEMS (visited cells, cell contents, moves, ...), and the rule
survives only if one consistent item <-> character mapping fits BOTH examples
at once. Length has to match first, which already kills nearly everything.

Result as of 2026-12-21: nothing survives. The only rules that even produce the
right lengths are "the first 8 or 9 landing cells", and there the two walks
share no cell, so the mapping is vacuous rather than a reading. Recorded as a
negative so the family is not re-run.
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clue3_grid import cell, num, dr, is_star, step, crossed, walk   # noqa: E402

EXAMPLES = [((1, 4), "G0dcbA-A-"), ((3, 0), "BDfgFK-FC")]
QUESTION = (5, 6)


def seq_landings(start, k, incl_start):
    p = walk(*start, k)
    return p if incl_start else p[1:]


def seq_crossed(start, k, incl_start):
    out = [start] if incl_start else []
    x, y = start
    for _ in range(k):
        if is_star(x, y):
            break
        c = crossed(x, y)
        if not c:
            break
        out.extend(c)
        x, y = c[-1]
    return out


def seq_moves(start, k):
    out = []
    x, y = start
    for _ in range(k):
        if is_star(x, y):
            break
        out.append((num(x, y), dr(x, y)))
        nxt = step(x, y)
        if nxt is None:
            break
        x, y = nxt
    return out


TRAVERSALS = {}
for _k in range(1, 15):
    for _i in (True, False):
        TRAVERSALS[f"landings k={_k} start={_i}"] = (
            lambda s, k=_k, i=_i: seq_landings(s, k, i))
        TRAVERSALS[f"crossed  k={_k} start={_i}"] = (
            lambda s, k=_k, i=_i: seq_crossed(s, k, i))
    TRAVERSALS[f"moves    k={_k}"] = (lambda s, k=_k: seq_moves(s, k))

VIEWS = {
    "cell (x,y)": lambda it: it,
    "cell content": lambda it: cell(*it) if isinstance(it[1], int) else it,
    "number": lambda it: cell(*it)[0] if isinstance(it[1], int) else it[0],
    "direction": lambda it: cell(*it)[1] if isinstance(it[1], int) else it[1],
    "column": lambda it: it[0] if isinstance(it[1], int) else None,
    "row": lambda it: it[1] if isinstance(it[1], int) else None,
}


def consistent(pairs, bijective):
    f, g = {}, {}
    for item, ch in pairs:
        if item is None:
            return False
        if f.setdefault(item, ch) != ch:
            return False
        if bijective and g.setdefault(ch, item) != item:
            return False
    return True


def run(examples, drop_dash, bijective):
    hits = []
    for tname, tf in TRAVERSALS.items():
        seqs, strs = [], []
        for start, s in examples:
            chars = [c for c in s if c != "-"] if drop_dash else list(s)
            seq = tf(start)
            if len(seq) != len(chars):
                break
            seqs.append(seq)
            strs.append(chars)
        else:
            for rev in (False, True):
                for vname, vf in VIEWS.items():
                    pairs = []
                    for seq, chars in zip(seqs, strs):
                        pairs += list(zip([vf(i) for i in (seq[::-1] if rev else seq)],
                                          chars))
                    if consistent(pairs, bijective):
                        hits.append((tname, vname, "reversed" if rev else "forward"))
    return hits


if __name__ == "__main__":
    variants = [("as read", EXAMPLES),
                ("first string without its 9th glyph",
                 [((1, 4), "G0dcbA-A"), ((3, 0), "BDfgFK-FC")])]
    total = 0
    for label, ex in variants:
        for drop in (True, False):
            for bij in (True, False):
                h = run(ex, drop, bij)
                total += len(h)
                print(f"{label:34s} dash={'dropped' if drop else 'kept':7s} "
                      f"bijective={str(bij):5s} -> {len(h)} rules survive")
                for x in h:
                    print("     ", x)
    print(f"\ntotal surviving rules: {total}")

    print("\nlengths each traversal produces, for the two examples and the question:")
    for tname, tf in TRAVERSALS.items():
        a, b, c = (len(tf((1, 4))), len(tf((3, 0))), len(tf(QUESTION)))
        if (a, b) in ((9, 9), (8, 9), (8, 8), (7, 8), (7, 9), (6, 7)):
            print(f"   {tname:24s} (1,4):{a}  (3,0):{b}  (5,6):{c}")
