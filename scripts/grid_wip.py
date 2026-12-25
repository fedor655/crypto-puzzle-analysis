"""SUPERSEDED by scripts/clue3_grid.py, which carries the pixel-verified grid
and re-derives every published structural fact from it. Kept only as history.

Clue 3 (`wasd`) grid tracer -- WORK IN PROGRESS, NOT A RESULT.

The clue is a 10x10 grid of (number, direction) cells with 4 numbered stars.
Two worked examples are drawn in the sand of Beach.png:
    (1,4) -> "G0dcbA-A"      (3,0) -> "B0fgFK-FC"      question: (5,6)
So the traversal rule is *self-checkable*: the right rule reproduces both
example outputs with no wallet involved.

!!! WARNING !!!
The grid `G` below was transcribed ROUGHLY from a zoomed screenshot and is
NOT verified cell-by-cell. The mapping from (number, direction) to an output
character (where do letters like G/A/d come from?) is also NOT solved. Do not
trust this output. This file only sets up the tracing scaffold for the next
attempt.
"""

# UNVERIFIED transcription -- each cell: (number, direction); '*' = numbered star.
G = """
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
""".split("\n")
G = [r.split() for r in G if r.strip()]
assert len(G) == 10 and all(len(r) == 10 for r in G), (len(G), [len(r) for r in G])

DIR = {"U": (0, -1), "D": (0, 1), "L": (-1, 0), "R": (1, 0)}

def cell(x, y):  return G[y][x]
def num(x, y):   return int(cell(x, y)[0])
def dr(x, y):    return cell(x, y)[1]
def star(x, y):  return dr(x, y) == "*"

def nxt(x, y):
    n = num(x, y); dx, dy = DIR[dr(x, y)]
    return (x + n * dx, y + n * dy)

def passed(x, y):
    """cells stepped over during this jump, excluding start, including landing"""
    n = num(x, y); dx, dy = DIR[dr(x, y)]
    return [(x + i * dx, y + i * dy) for i in range(1, n + 1)]

def trace(x, y, steps=12):
    path = [(x, y)]
    for _ in range(steps):
        if star(x, y):
            break
        nx, ny = nxt(x, y)
        if not (0 <= nx <= 9 and 0 <= ny <= 9):
            path.append(("OOB", nx, ny)); break
        x, y = nx, ny
        path.append((x, y))
    return path

if __name__ == "__main__":
    for (sx, sy), target in [((1, 4), "G0dcbA-A"), ((3, 0), "B0fgFK-FC")]:
        print(f"\n==== start ({sx},{sy})  target {target!r} (len {len(target)}) ====")
        p = trace(sx, sy, 12)
        print("landings:", p)
