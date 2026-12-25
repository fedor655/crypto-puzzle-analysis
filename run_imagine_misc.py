import sys, itertools, os
from Crypto.Cipher import AES
from oracle import check_key, check, SEGS

# --- self-test of the oracle mechanics: build a ciphertext that must fire ---
k = os.urandom(32); iv = b"0123456789abcdef"
ct = AES.new(k, AES.MODE_CBC, iv).encrypt(b"ABCDEFGH" + b"\x08"*8)
p = AES.new(k, AES.MODE_CBC, iv).decrypt(ct)
assert p[8:16] == b"\x08"*8, "oracle logic broken"
print("oracle self-test ok")

BEACH = b"536531#276755365"
hits = []
def t1(s, tag):
    s = s.replace(" ", "").lower()
    if len(s) != 16: return
    if check_key(1, s.encode("latin-1") + BEACH):
        hits.append((tag, s)); print("HIT seg1", tag, s)

n = 0
# ---- numeric derivations of the printed number ----
layouts = {"pearl": ["19411207","19410712","12071941","07121941"],
           "literal": ["19410712","19411207","07121941","12071941"]}
nums = sorted(set(layouts["pearl"]))
years = [0, 4, 40, 1940, 1941, 1945, 1971, 1980, 1981, 2020, 2021]
for L in nums:
    v = int(L)
    cands = set()
    for Y in years:
        for r in (v+Y, v-Y, abs(Y-v)):
            s8 = f"{r:08d}"[-8:]
            cands.add(s8+s8); cands.add("".join(c*2 for c in s8))
    for r in (2*v, v*v, v//2, v+int(L[::-1]), v*2+1):
        s = str(r)
        cands.add(s.zfill(16)[-16:]); cands.add((s+s)[:16]); cands.add((s.zfill(8)[-8:])*2)
    cands.add(f"{v:016x}"); cands.add(f"{v:08x}"*2); cands.add(f"{v:016o}"[-16:]); cands.add(f"{v:08o}"[-8:]*2)
    cands.add(f"{v:016b}"[-16:]); cands.add(f"{v:b}"[-16:])
    for s in cands:
        n += 1; t1(s, f"num[{L}]")
# sums / products of two layouts
for a, b in itertools.permutations(nums, 2):
    for r in (int(a)+int(b), abs(int(a)-int(b))):
        s = str(r); n += 1; t1(s.zfill(16)[-16:], "sum"); n += 1; t1((s.zfill(8)[-8:])*2, "sum2")

# ---- 8-letter words paired with each digit layout, both orders ----
words8 = ["december","infamous","imaginet","pearlhar","harbor41","lifetime","fortoday","livinfor",
          "johnlenn","lennon40","written2","thesecon","fateful1","yearsago","twice","infamy","today"]
for w in words8:
    for L in nums + ["19801208","19800812","12081980","08121980"]:
        if len(w) + len(L) == 16:
            n += 2; t1(w+L, "word+num"); t1(L+w, "num+word")

# ---- phrases of exactly 16 chars ----
phrases = """willliveininfamy rememberdecember infamyinfamy1941 markdavidchapman strawberryfields
december7th,1941 fortodayfortoday livinforlivinfor imaginelifetaken lifewastakenaway anumberinitsplace
pearlharbor19411 pearlharborattack pearlharborhawaii thedayofinfamy19 dayofinfamydayof infamydayinfamyday
livinginfamytoday johnlennon198012 johnlennon121980 lennonlennon1980 lennon1980lennon imagineimagine41
1941194119411941 1945194519451945 1981198119811981 2020202020202020 fourfourfourfour 4444444444444444
fortyfortyfortyf forforforforforf december7december decemberseventh7 7thdecember19417 decembertheseven
december81980nyc dakotabuilding80 thedakotanewyork centralparkwest1 doublefantasy198 startingover1980
nineteenfortyfiv nineteeneightyon twentytwentyeigh twentytwentytwen pearlharbor7dec4 pearlharbordec07
adatewhichwillli datewhichwilllive whichwillliveinin liveininfamyinfam infamousinfamous1 worldhistoryinfa
oahuhawaii194112 hawaii1941120707 1941120707481941 0748194107481941 0755194107551941 075519411207hawa
1207194112071945 1945120719411207 1941120719451207 1207194519411207 19411207x2infamy
""".split()
for s in phrases:
    n += 1; t1(s, "phrase")

# ---- punctuated mixed-length pairs for the 1941 dates and a few derived years ----
def punct_forms(y, m, d):
    Y=str(y); yy=Y[-2:]; M=f"{m:02d}"; D=f"{d:02d}"; mm=str(m); dd=str(d)
    out=set()
    for sep in "/-.":
        for a in (f"{mm}{sep}{dd}{sep}{Y}", f"{dd}{sep}{mm}{sep}{Y}", f"{Y}{sep}{mm}{sep}{dd}", f"{Y}{sep}{dd}{sep}{mm}",
                  f"{M}{sep}{D}{sep}{Y}", f"{D}{sep}{M}{sep}{Y}", f"{Y}{sep}{M}{sep}{D}", f"{Y}{sep}{D}{sep}{M}",
                  f"{mm}{sep}{dd}{sep}{yy}", f"{dd}{sep}{mm}{sep}{yy}", f"{yy}{sep}{mm}{sep}{dd}", f"{yy}{sep}{dd}{sep}{mm}",
                  f"{M}{sep}{D}{sep}{yy}", f"{D}{sep}{M}{sep}{yy}", f"{yy}{sep}{M}{sep}{D}", f"{yy}{sep}{D}{sep}{M}"):
            out.add(a)
    mon = ["jan","feb","mar","apr","may","jun","jul","aug","sep","oct","nov","dec"][m-1]
    full = ["january","february","march","april","may","june","july","august","september","october","november","december"][m-1]
    for a in (f"{mon}{dd}{Y}", f"{mon}{dd},{Y}", f"{mon}.{dd},{Y}", f"{mon}.{dd}.{Y}", f"{dd}{mon}{Y}", f"{dd}{mon}{yy}", f"{mon}{dd}{yy}",
              f"{full}{dd}{Y}", f"{full}{dd},{Y}", f"{full}{dd}", f"{full}{dd}{yy}", f"{dd}{full}{Y}", f"{dd}{full}", f"{full}{Y}", f"{mon}{Y}",
              f"{Y}{mon}{dd}", f"{Y}{full}{dd}", Y, yy, f"{M}{D}", f"{D}{M}", f"{mm}{dd}", f"{dd}{mm}", f"{M}{D}{yy}", f"{D}{M}{yy}", f"{yy}{M}{D}", f"{yy}{D}{M}",
              f"{Y}{M}{D}", f"{Y}{D}{M}", f"{M}{D}{Y}", f"{D}{M}{Y}"):
        out.add(a)
    return out
for (y,m,d) in [(1941,12,7),(1941,7,12),(1941,12,8),(1945,12,7),(1945,7,12),(1981,12,7),(1981,7,12),(1980,12,8),(2020,12,8),(1984,12,8)]:
    F = list(punct_forms(y,m,d))
    for a in F:
        if len(a) == 16: n += 1; t1(a, f"punct{y}")
        if len(a) == 8: n += 1; t1(a+a, f"punct2x{y}")
    for a, b in itertools.product(F, repeat=2):
        if len(a)+len(b) == 16 and a != b:
            n += 1; t1(a+b, f"punctpair{y}")
print("seg1 candidates tested:", n, "hits:", hits)

# ---- segment 3: ship candidates x the nine 8-letter direction words ----
wasd = ["fiveleft","fourleft","nineleft","fivedown","fourdown","ninedown","sixright","tworight","oneright"]
ship = """jackdawsonandrosebukater jackandrosedewittbukater jamescameronstitanic1997 iamthekingoftheworld1997
theunsinkablermstitanic1 rmstitanic15thapril1912 titanicsinks15april19122 nothingonearthcouldcome
collidewithdestiny1997xx harlandandwolffbelfast12 whitestarlinermstitanic1 captainedwardjohnsmith12
myheartwillgooncelinedio celinedionmyheartwillgoo thegreatundertakericeber theicebergthegreatundert
redskyatnightsailorsdeli sailorsdelightredskyatni womenandchildrenfirst191 theshipofdreamsrmstitani
rmstitanicshipofdreams12 titanicthenightlivesonon anighttoremember1958film titanicapril14th1912nigh
thenightthetitanicsank12 nearfarwhereveryouaretit youjumpijumpjackandrose illneverletgojackinever
tomakeeachdaycountjackda jackdawsonrosedewittbuka leonardodicapriokatewins titanic1997jamescameronx
""".split()
# pad/trim is not allowed: only exact 24-char strings count
ship = [s for s in ship if len(s) == 24]
m = 0
for w in wasd:
    for s in ship:
        m += 1
        if check(3, w, s): print("HIT seg3", w, s)
print("seg3 pairs tested:", m, "(ship list size", len(ship), ")")
