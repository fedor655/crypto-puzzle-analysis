# My own code. Reimplements the author's published segment oracle (verified by witness).
import base64
from Crypto.Cipher import AES
IV4=b"seconds_of_dream"
CT4=base64.b64decode("7CZlZjwCMGUb/TZm07b9dg==")
def seg4(scr,sky):
    k=(scr+sky).encode()
    if len(k)!=32: return None
    pt=AES.new(k,AES.MODE_CBC,IV4).decrypt(CT4)
    if pt[8:]!=b"\x08"*8: return None
    return pt[:8]

TRACKS=["fewandfarbetween","thesuffocatingcarrier","thesurrogate","exitlight",
        "ghostmarch","nocturnalsugars","allartmustdie","daylightbrings",
        "hillsoflife","asseenfromafar","thegreatadventure","sequels","secondsofdream"]
CELLS="ehk-bqNEFRUn-"   # clue 8, 13 cells, dashes at 4 and 13
Av=lambda ch: ord(ch.upper())-64   # A=1..Z=26

# ---- clue 8 (sky) candidate families, each must be 17 chars ----
def digitize(letters):
    return "".join(str(Av(c)) for c in letters if c.isalpha())

skies={}
def add_sky(s,tag):
    if len(s)==17 and s.isascii():
        skies.setdefault(s,tag)

# 1. concat alphabet positions of the 11 letter cells
add_sky("".join(str(Av(c)) for c in CELLS if c.isalpha()), "digits-of-letters")
# reversed
add_sky("".join(str(Av(c)) for c in CELLS if c.isalpha())[::-1], "digits-rev")

# 2. track-rule witness decode (cell i -> track, then title[i])
def witness(cells, wrap):
    out=[]
    for i,ch in enumerate(cells,1):
        if ch=="-":
            n=i
        else:
            v=Av(ch)
            n = ((v-1)%13)+1 if wrap=="mod" else (v if v<=13 else None)
        if n is None or not(1<=n<=13): out.append("?"); continue
        t=TRACKS[n-1]
        out.append(t[i-1] if 1<=i<=len(t) else "?")
    return "".join(out)
for cells,ct in (("ehk-bqNEFRUn-","13"),("ehkbqNEFRUn","11")):
    w=witness(cells,"mod")
    if "?" not in w:
        add_sky(digitize(w),"witness-"+ct+"-digits")
        if len(w)==17: add_sky(w,"witness-"+ct+"-letters")

# ---- clue 2 (scramble) candidate families, each must be 15 chars ----
S="s-bcBPEFfJDfeFmksmPOkChDhrgBqjD-i---ffeNB"
CAP=[i for i,c in enumerate(S) if c.isupper()]
assert len(CAP)==15
Lv=lambda ch: ord(ch)-96   # a=1..z=26

# adjacent lowercase groups (preceding run, following run, within-dash-chunk)
def runs(i):
    b=[]; j=i-1
    while j>=0 and S[j].islower(): b.append(Lv(S[j])); j-=1
    b.reverse()
    a=[]; j=i+1
    while j<len(S) and S[j].islower(): a.append(Lv(S[j])); j+=1
    return b,a
GB={i:runs(i) for i in CAP}

scrs={}
def add_scr(s,tag):
    if len(s)==15 and s.isascii(): scrs.setdefault(s,tag)

# DIGIT families: per capital, combine value with adjacent lowercase, -> single digit
for grp in ("prevrun","nextrun","prev1","next1","none"):
    for op in ("+","-"):
        for red in ("mod10","mod10m1","absmod10"):
            for base0 in (False,True):
                w=[]
                ok=True
                for i in CAP:
                    cv=Av(S[i])-(1 if base0 else 0)
                    b,a=GB[i]
                    if grp=="prevrun": g=sum(b)
                    elif grp=="nextrun": g=sum(a)
                    elif grp=="prev1": g=b[-1] if b else 0
                    elif grp=="next1": g=a[0] if a else 0
                    else: g=0
                    n = cv+g if op=="+" else cv-g
                    if red=="mod10": d=n%10
                    elif red=="mod10m1": d=(n-1)%10
                    else: d=abs(n)%10
                    w.append(str(d))
                add_scr("".join(w),"digit|%s|%s|%s|b0=%s"%(grp,op,red,base0))

# capital value itself mod 10 (ignore lowercase) and +/- running
for base0 in (False,True):
    w="".join(str((Av(S[i])-(1 if base0 else 0))%10) for i in CAP)
    add_scr(w,"capval-mod10-b0=%s"%base0)

# running add caps / sub lowercase, emit digit at each capital
for reset in (True,False):
    for red in ("mod10","mod10m1","absmod10"):
        tot=0; w=[]
        for ch in S:
            if ch=="-":
                if reset: tot=0
                continue
            tot += Av(ch) if ch.isupper() else -Lv(ch)
            if ch.isupper():
                if red=="mod10": w.append(str(tot%10))
                elif red=="mod10m1": w.append(str((tot-1)%10))
                else: w.append(str(abs(tot)%10))
        add_scr("".join(w),"run-digit|reset=%s|%s"%(reset,red))

# LETTER families (capital +/- adjacent lowercase -> letter), a1/a0
for grp in ("prevrun","nextrun","prev1","next1"):
    for op in ("+","-"):
        for mp in ("a1","a0"):
            w=[]
            for i in CAP:
                cv=Av(S[i]); b,a=GB[i]
                g = (sum(b) if grp=="prevrun" else sum(a) if grp=="nextrun" else (b[-1] if (grp=="prev1" and b) else (a[0] if (grp=="next1" and a) else 0)))
                n = cv+g if op=="+" else cv-g
                w.append(chr((n-1)%26+97) if mp=="a1" else chr(n%26+97))
            add_scr("".join(w),"letter|%s|%s|%s"%(grp,op,mp))

print("sky candidates:",len(skies))
for s,t in skies.items(): print("  ",s,t)
print("scramble candidates:",len(scrs))

hits=0; tested=0
for scr in scrs:
    for sky in skies:
        tested+=1
        r=seg4(scr,sky)
        if r:
            hits+=1
            print("MATCH!! scramble=%s (%s) sky=%s (%s) -> %s"%(scr,scrs[scr],sky,skies[sky],r.hex()))
print("tested",tested,"hits",hits)
