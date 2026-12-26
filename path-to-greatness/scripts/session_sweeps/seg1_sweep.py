"""Segment 1 = imagine(16) + beach(16).  beach now CONFIRMED from audio:
degrees in D# minor = 5 3 6 5 3 1 2 7 6 7 5 5 3 6 5, bend on note 6 -> 16 chars.
Sweep a broad imagine(16) set x beach encoding variants.  Cheap and focused.
"""
import os, sys, itertools
REPO = r"C:\Users\semin\OneDrive\Рабочий стол\Проекты\crypto-puzzle-analysis\scripts"
sys.path.insert(0, REPO)
import ptgkit
assert ptgkit.selftest(), "oracle selftest failed"

# ---------- beach variants (confirmed melody, 16 chars) ----------
D1 = [5,3,6,5,3,1,2,7,6,7,5,5,3,6,5]          # do=1
D0 = [4,2,5,4,2,0,1,6,5,6,4,4,2,5,4]          # do=0
def with_bend(degs, bendrep, pos=5):
    s=[str(d) for d in degs]
    s[pos]=bendrep                              # note 6 becomes 2 chars
    out="".join(s)
    return out
beach=set()
for degs in (D1,D0):
    for br in ["1#","#1","1b","b1","12","21","11","10","01","16","61","13","31","15","51"]:
        base = degs if degs is D1 else degs
        # replace the note-6 digit (value 1 or 0) with the 2-char rep
        s=[str(d) for d in base]; s[5]=br; cand="".join(s)
        if len(cand)==16: beach.add(cand)
        if len(cand)==16: beach.add(cand[::-1])
# also: 15 degrees + one extra char appended/prepended
for degs in (D1,D0):
    base="".join(str(d) for d in degs)         # 15
    for extra in "0123456789#b":
        beach.add((base+extra)[:16]) if len(base+extra)==16 else None
        beach.add((extra+base)) if len(extra+base)==16 else None
beach={b for b in beach if len(b)==16}

# ---------- imagine candidates (16 chars) ----------
def fmts(y,m,d):
    y=f"{y:04d}"; m=f"{m:02d}"; d=f"{d:02d}"
    return {y+m+d, y+d+m, m+d+y, d+m+y}
imagine=set()
# the printed number and the Pearl Harbor / swapped dates, written twice or two-format
base_dates=[(1941,7,12),(1941,12,7),(1941,7,12)]
eight=set()
for (y,m,d) in [(1941,7,12),(1941,12,7)]:
    eight|=fmts(y,m,d)
eight|={"19410712","12071941","07121941","19411207","12419417"}  # incl given + variants
for a in eight:
    if len(a)==8:
        imagine.add(a+a)                        # written twice
        imagine.add(a+a[::-1])
for a in eight:
    for b in eight:
        if len(a)==8 and len(b)==8:
            imagine.add(a+b)                    # one date, two formats (and all pairs)
# the given number with simple transforms, padded/doubled to 16
g="19410712"
imagine|={g+g, g+g[::-1], g[::-1]+g, (g+"00000000")[:16], ("00000000"+g)[-16:]}
# "that number of years past" interpretations (years since 1941 to 2021 build etc.) - a few
for yy in ["1941","2021","1980","1941"]:
    imagine.add((g+yy+yy)[:16])
imagine={a for a in imagine if len(a)==16}

print(f"beach variants: {len(beach)}   imagine candidates: {len(imagine)}")
rep={}
hits=ptgkit.sweep(1, list(imagine), list(beach), rep)
print(f"pairs tested: {rep.get('tested')} (imagine={rep.get('lefts')} beach={rep.get('rights')})")
print("MATCHES:", hits if hits else "none")
print("beach sample:", sorted(beach)[:4])
