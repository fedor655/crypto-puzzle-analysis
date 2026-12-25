"""Segment 1, lead #2: imagine as a WORD/phrase (not a date), x confirmed beach.
The poem rewrites Lennon and ends 'written twice / The infamous way' + 19410712.
Test poem/Lennon/Pearl-Harbor/infamy 16-char readings against the verified melody.
"""
import os, sys
REPO = r"C:\Users\semin\OneDrive\Рабочий стол\Проекты\crypto-puzzle-analysis\scripts"
sys.path.insert(0, REPO)
import ptgkit
assert ptgkit.selftest(), "oracle selftest failed"

# confirmed beach variants (do=1/0, bend reps, reversed)
D1=[5,3,6,5,3,1,2,7,6,7,5,5,3,6,5]; D0=[4,2,5,4,2,0,1,6,5,6,4,4,2,5,4]
beach=set()
for degs in (D1,D0):
    for br in ["1#","#1","1b","b1","12","21","11","10","16","61","13","15"]:
        s=[str(d) for d in degs]; s[5]=br; c="".join(s)
        if len(c)==16: beach.add(c); beach.add(c[::-1])
for degs in (D1,D0):
    b="".join(str(d) for d in degs)
    for ex in "0123456789#b":
        if len(b+ex)==16: beach.add(b+ex); beach.add(ex+b)
beach={b for b in beach if len(b)==16}

# imagine word/phrase candidates, 16 chars (space-removed, lowercase)
raw = [
    # FDR "a date which will live in infamy"
    "adaythatwilllive","adatethatwilllive"[:16],"willliveininfamy","liveonininfamy__",
    "adaywhichwilllif"[:16],"dateliveininfamy","adaylivininfamy_",
    # infamous / doubled
    "infamousinfamous","theinfamouswayxx","infamywayinfamyw",
    # 1941 spelled / Pearl Harbor
    "nineteenfortyone","pearlharbornavy_","pearlharbor1941_","rememberpearlhar",
    "attackonpearlhar","dayofinfamy_1941","dayofinfamydayof",
    # Lennon / Imagine lyric
    "imaginethepeople","livinglifetodayx","imaginealltheppl"[:16],"livinglifeinpeac",
    "livinglifeinpeace"[:16],"imagineimagine__","nothingtokillfor","nothingtodiefor_",
    "aboveusonlyskyxx","imagineallpeople","todaytodaytodayx",
    # date spelled twice-ish
    "decemberseventhx","julytwelfthx1941","seventhdecember_",
    # the given number doubled / transformed (sanity, mostly covered)
    "1941071219410712","1207194112071941","1941120719411207",
]
imagine = sorted({ r.replace(" ","").lower() for r in raw if len(r.replace(" ",""))==16 })

print(f"imagine candidates (16): {len(imagine)}")
print(f"beach variants (16): {len(beach)}")
rep={}
hits=ptgkit.sweep(1, imagine, list(beach), rep)
print(f"pairs tested: {rep.get('tested')} (imagine={rep.get('lefts')} beach={rep.get('rights')})")
print("MATCHES:", hits if hits else "none")
if not hits:
    print("imagine list:", imagine)
