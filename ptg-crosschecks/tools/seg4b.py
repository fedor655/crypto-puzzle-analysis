import base64
from Crypto.Cipher import AES
IV4=b"seconds_of_dream"; CT4=base64.b64decode("7CZlZjwCMGUb/TZm07b9dg==")
def seg4(scr,sky):
    k=(scr+sky).encode()
    if len(k)!=32: return None
    pt=AES.new(k,AES.MODE_CBC,IV4).decrypt(CT4)
    return pt[:8] if pt[8:]==b"\x08"*8 else None

Av=lambda ch: ord(ch.upper())-64
TRACKS=["fewandfarbetween","thesuffocatingcarrier","thesurrogate","exitlight",
        "ghostmarch","nocturnalsugars","allartmustdie","daylightbrings",
        "hillsoflife","asseenfromafar","thegreatadventure","sequels","secondsofdream"]
CELLS="ehk-bqNEFRUn-"

# ---------- sky (clue 8) candidates, 17 chars ----------
skies={}
def addk(s,t):
    if isinstance(s,str) and len(s)==17 and s.isascii(): skies.setdefault(s,t)
letters_digits="".join(str(Av(c)) for c in CELLS if c.isalpha())
addk(letters_digits,"digits-of-letters")           # 58112171456182114
addk(letters_digits[::-1],"digits-rev")
# track rule, 12 and 13 cells, digitized
def witness(cells):
    o=[]
    for i,ch in enumerate(cells,1):
        n=i if ch=="-" else ((Av(ch)-1)%13)+1
        t=TRACKS[n-1]; o.append(t[i-1] if 1<=i<=len(t) else "?")
    return "".join(o)
for cells in (CELLS, CELLS[:-1], CELLS.replace("-","")):
    w=witness(cells)
    if "?" not in w:
        d="".join(str(Av(c)) for c in w); addk(d,"trackrule-dig")
        addk(w if len(w)==17 else "","trackrule-letters")
# also: values of cells incl dash as 0, concatenated
addk("".join(("0" if c=="-" else str(Av(c))) for c in CELLS),"vals-dash0")

# ---------- scramble (clue 2) candidates, 15 chars ----------
S="s-bcBPEFfJDfeFmksmPOkChDhrgBqjD-i---ffeNB"
CAP=[i for i,c in enumerate(S) if c.isupper()]
DASH=[i for i,c in enumerate(S) if c=="-"]
def Lv(ch,base1=True): return ord(ch)-(96 if base1 else 97)
def context(i,kind):
    # various local lowercase contexts for capital at i
    b=[];j=i-1
    while j>=0 and S[j].islower(): b.append(j); j-=1
    b.reverse()
    a=[];j=i+1
    while j<len(S) and S[j].islower(): a.append(j); j+=1
    lo=max([x for x in DASH if x<i],default=-1); hi=min([x for x in DASH if x>i],default=len(S))
    chb=[j for j in range(lo+1,i) if S[j].islower()]
    cha=[j for j in range(i+1,hi) if S[j].islower()]
    allb=[j for j in range(0,i) if S[j].islower()]
    m={"prevrun":b,"nextrun":a,"prev1":b[-1:],"next1":a[:1],"chunkb":chb,"chunka":cha,"allbefore":allb,"none":[]}
    return m[kind]
scrs={}
def adds(s,t):
    if isinstance(s,str) and len(s)==15 and s.isascii(): scrs.setdefault(s,t)
# direct capitals and transforms
caps=[S[i] for i in CAP]
adds("".join(caps).lower(),"caps-direct")
adds("".join(caps[::-1]).lower(),"caps-rev")
for sh in range(26):
    adds("".join(chr((Av(c)-1+sh)%26+97) for c in caps),"caps-caesar%d"%sh)
# per-capital functions
for kind in ("prevrun","nextrun","prev1","next1","chunkb","chunka","allbefore","none"):
    for op in ("+","-"):
        for base1 in (True,False):
            ctxvals=[[Lv(S[j],base1) for j in context(i,kind)] for i in CAP]
            for agg in ("sum","first","last","max","min","cnt"):
                def A(v):
                    if not v: return 0
                    return {"sum":sum(v),"first":v[0],"last":v[-1],"max":max(v),"min":min(v),"cnt":len(v)}[agg]
                g=[A(v) for v in ctxvals]
                base=[Av(c)-(0 if base1 else 1) for c in caps]
                vals=[(bv+gg) if op=="+" else (bv-gg) for bv,gg in zip(base,g)]
                # digit reductions
                for red,fn in (("mod10",lambda n:n%10),("mod10m1",lambda n:(n-1)%10),("absmod10",lambda n:abs(n)%10)):
                    adds("".join(str(fn(n)) for n in vals),"dig|%s|%s|b1=%s|%s|%s"%(kind,op,base1,agg,red))
                # letter reductions
                for red,fn in (("a1",lambda n:chr((n-1)%26+97)),("a0",lambda n:chr(n%26+97))):
                    adds("".join(fn(n) for n in vals),"let|%s|%s|b1=%s|%s|%s"%(kind,op,base1,agg,red))
# running add-caps/sub-lower emit at caps
for reset in (True,False):
    for base1 in (True,False):
        tot=0;wd=[];wl=[]
        for ch in S:
            if ch=="-":
                if reset: tot=0
                continue
            tot+= (Av(ch) if ch.isupper() else -Lv(ch,base1))
            if ch.isupper():
                wd.append(str(tot%10)); wl.append(chr((tot-1)%26+97))
        adds("".join(wd),"run-dig|reset=%s|b1=%s"%(reset,base1))
        adds("".join(wl),"run-let|reset=%s|b1=%s"%(reset,base1))

print("skies:",len(skies),"scrambles:",len(scrs),"pairs:",len(skies)*len(scrs))
hits=0
for scr in scrs:
    for sky in skies:
        r=seg4(scr,sky)
        if r:
            hits+=1; print("MATCH!!",scr,scrs[scr],"|",sky,skies[sky],"->",r.hex())
print("hits",hits)
