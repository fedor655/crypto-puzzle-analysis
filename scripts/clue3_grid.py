"""Path to Greatness, clue 3 ("wasd"): the 10x10 grid, transcribed pixel by pixel.

Source: clues/clue3_wasd.jpg (2560x1440, sha256 15c5fae6...), panel at
x 930..1620, y 460..1010, read at 2x after a 1/99.5 percentile stretch.

Cell = (number, direction); direction in U D L R; '*' is a numbered star.
(x, y) = (column, row), origin top left -- the convention the Beach.png sand
legend states, "0,0 - 9,0" over "0,9 - 9,9".

Running this file re-derives, from the transcription alone, every structural
fact the upstream repository records for this clue (its README, fact 8) plus
the two star crossings contributed in its issue #53. All of them check out,
which is what makes the transcription trustworthy.
"""

RAW = """
7D 5R 2R 8D 3D 1R 5D 7L 4D 1L
2R 4R 1U 3* 5R 5D 6D 6D 2L 1D
3D 6R 3R 1R 4D 7D 6D 1U 8L 3L
3R 5R 5R 3U 5R 2D 1L 3D 2U 1D
1U 6R 3R 3D 1L 4U 1* 4U 2D 9L
2R 3U 3U 3U 4U 3D 2R 4D 4U 6L
5U 5U 4R 3D 3L 5L 3L 2R 6L 6U
2R 4U 3U 5R 2U 4L 2D 2L 5U 4L
1D 4U 2* 4R 4U 4R 2L 3U 4* 8L
9R 4U 6U 2L 2U 3L 6L 1R 4L 4U
"""

G = [r.split() for r in RAW.strip().split("\n")]
assert len(G) == 10 and all(len(r) == 10 for r in G)

DIR = {"U": (0, -1), "D": (0, 1), "L": (-1, 0), "R": (1, 0)}


def cell(x, y):    return G[y][x]
def num(x, y):     return int(G[y][x][0])
def dr(x, y):      return G[y][x][1]
def is_star(x, y): return dr(x, y) == "*"
def inside(x, y):  return 0 <= x <= 9 and 0 <= y <= 9


STARS = {(x, y): num(x, y) for y in range(10) for x in range(10) if is_star(x, y)}


def step(x, y):
    """Landing cell of the jump from (x, y); None from a star or off the board."""
    if is_star(x, y):
        return None
    n = num(x, y)
    dx, dy = DIR[dr(x, y)]
    nx, ny = x + n * dx, y + n * dy
    return (nx, ny) if inside(nx, ny) else None


def crossed(x, y):
    """Cells stepped over by the jump from (x, y): the intermediates, then the landing."""
    if is_star(x, y):
        return []
    n = num(x, y)
    dx, dy = DIR[dr(x, y)]
    out = []
    for i in range(1, n + 1):
        cx, cy = x + i * dx, y + i * dy
        if not inside(cx, cy):
            break
        out.append((cx, cy))
    return out


def walk(x, y, moves):
    """Landing cells, the starting cell first."""
    path = [(x, y)]
    for _ in range(moves):
        nxt = step(x, y)
        if nxt is None:
            break
        x, y = nxt
        path.append((x, y))
    return path


def _checks():
    out = []
    off = [(x, y) for y in range(10) for x in range(10)
           if not is_star(x, y) and step(x, y) is None]
    out.append(("no cell's jump leaves the grid", off == [], off))

    pred = {}
    for y in range(10):
        for x in range(10):
            s = step(x, y)
            if s:
                pred.setdefault(s, []).append((x, y))
    nopred = [(x, y) for y in range(10) for x in range(10) if (x, y) not in pred]
    out.append(("exactly 8 cells have no predecessor", len(nopred) == 8, nopred))

    cyc, x, y = set(), 1, 4
    while (x, y) not in cyc:
        cyc.add((x, y))
        x, y = step(x, y)
    out.append(("the arrows form a single cycle of length 92", len(cyc) == 92, len(cyc)))

    out.append(("the 4 stars carry 1, 2, 3, 4",
                sorted(STARS.values()) == [1, 2, 3, 4], STARS))
    out.append(("no jump ever lands on a star",
                not any(is_star(*s) for s in pred), None))
    out.append(("(1,4) is 6R and crosses star 1 after 5 cells",
                cell(1, 4) == "6R" and crossed(1, 4)[4] == (6, 4), crossed(1, 4)))
    out.append(("(3,0) is 8D and crosses star 3 after 1 cell",
                cell(3, 0) == "8D" and crossed(3, 0)[0] == (3, 1), crossed(3, 0)))
    return out


if __name__ == "__main__":
    ok = True
    for name, passed, detail in _checks():
        print(f"[{'OK ' if passed else 'FAIL'}] {name}   {detail if not passed else ''}")
        ok &= passed
    print("ALL CHECKS PASS" if ok else "TRANSCRIPTION DISAGREES WITH A PUBLISHED FACT")

    print("\nthe three cells the sand names:")
    for s in [(1, 4), (3, 0), (5, 6)]:
        print(f"  {s} = {cell(*s)}  crosses {crossed(*s)}")
