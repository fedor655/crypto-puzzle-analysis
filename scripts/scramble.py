"""Reasoned, deterministic readings of clue 2 (scramble) tested against the
known sky value. Not a sweep: a small set of clean interpretations of the
published rule 'With your capital, addition. To the lower, subtract.'
"""
import sys
sys.path.insert(0, ".")
import ptgkit

SKY = "58112171456182114"          # clue 8, alphabet-index reading, 17 chars
STR = "s-bcBPEFfJDfeFmksmPOkChDhrgBqjD-i---ffeNB"

def val(ch):      # a/A=1 .. z/Z=26
    return ord(ch.lower()) - 96

# Parse into tokens, tag capitals
cells = [c for c in STR]
caps_idx = [i for i, c in enumerate(cells) if c.isupper()]
assert len(caps_idx) == 15, len(caps_idx)

def groups_following():
    """each capital + lowercase letters after it until the next capital"""
    g = []
    for n, ci in enumerate(caps_idx):
        nxt = caps_idx[n + 1] if n + 1 < len(caps_idx) else len(cells)
        low = [val(cells[j]) for j in range(ci + 1, nxt) if cells[j].islower()]
        g.append((val(cells[ci]), low))
    return g

def groups_preceding():
    """each capital + lowercase letters before it since the previous capital"""
    g = []
    for n, ci in enumerate(caps_idx):
        prv = caps_idx[n - 1] if n > 0 else -1
        low = [val(cells[j]) for j in range(prv + 1, ci) if cells[j].islower()]
        g.append((val(cells[ci]), low))
    return g

def to_letter(v, base):      # base=0: 0->a ; base=1: 1->a
    return chr(((v - base) % 26) + 97)

def to_digit(v):
    return str(v % 10)

def build(groups, sign, mapper):
    out = []
    for base, low in groups:
        v = base + sign * sum(low)
        out.append(mapper(v))
    return "".join(out)

cands = {}
for gname, groups in (("foll", groups_following()), ("prec", groups_preceding())):
    for sname, sign in (("sub", -1), ("add", +1)):
        cands[f"{gname}-{sname}-letA1"] = build(groups, sign, lambda v: to_letter(v, 1))
        cands[f"{gname}-{sname}-letA0"] = build(groups, sign, lambda v: to_letter(v, 0))
        cands[f"{gname}-{sname}-dig"]  = build(groups, sign, to_digit)

# cumulative running total, emit at each capital
def cumulative(sign_low=-1, sign_cap=+1):
    acc = 0
    out = []
    for c in cells:
        if c == "-":
            continue
        if c.isupper():
            acc += sign_cap * val(c)
            out.append(acc)
        else:
            acc += sign_low * val(c)
    return out
cum = cumulative()
cands["cumul-letA1"] = "".join(to_letter(v, 1) for v in cum)
cands["cumul-letA0"] = "".join(to_letter(v, 0) for v in cum)
cands["cumul-dig"]   = "".join(to_digit(v) for v in cum)

# plain capitals, lowercased
cands["caps-only"] = "".join(cells[i] for i in caps_idx).lower()

print("sky =", SKY, "(17)")
print(f"{'model':18} {'candidate(15)':17} match")
hit = None
for name, cand in cands.items():
    c = cand[:15] if len(cand) >= 15 else cand
    ok = False
    if len(c) == 15:
        ok = ptgkit.test_pair(4, c, SKY)
    print(f"{name:18} {c:17} {'*** MATCH ***' if ok else ''}")
    if ok:
        hit = (name, c)

print()
print("RESULT:", "HIT " + repr(hit) if hit else "no match in this model set")
