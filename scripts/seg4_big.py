import sys, os, itertools
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import oracle as O

SEG=4
la,lb=O.SEGMENTS[SEG][3]   # (2,8) -> scramble(15)+sky(17)
def ok(left,right):
    key=(O.normalise_answer(la,left)+O.normalise_answer(lb,right)).encode()
    if len(key)!=32: return False
    return O.segment_oracle(SEG,key) is not None

S="s-bcBPEFfJDfeFmksmPOkChDhrgBqjD-i---ffeNB"
chars=list(S)
def cv(c,base,rev=False):
    i=ord(c.lower())-ord('a')
    if rev: i=25-i
    return i+base
def Ld(v,mode):   # map int -> output char
    if mode=='lo': return chr(ord('a')+(v%26))
    if mode=='up': return chr(ord('A')+(v%26))
    if mode=='dig': return str(v%10)
    return chr(ord('a')+(v%26))

scr=set()
def add(s):
    if len(s)==15: scr.add(s)

# capitals only
add(''.join(c for c in chars if c.isupper()).lower())

cap_pos=[i for i,c in enumerate(chars) if c.isupper()]

# ---- accumulator machines (both directions) ----
for seq_dir in ('fwd','rev'):
    seq = chars if seq_dir=='fwd' else chars[::-1]
    for base in (0,1):
        for rev in (False,True):
            for lowsign in (-1,1):
                for capsign in (-1,1):
                    for emit in ('after','before'):
                        for dash in ('skip','reset','toggle'):
                            for omode in ('lo','dig'):
                                acc=0; sgn=1; res=[]
                                for c in seq:
                                    if c=='-':
                                        if dash=='reset': acc=0
                                        elif dash=='toggle': sgn*=-1
                                        continue
                                    if c.isupper():
                                        v=capsign*cv(c,base,rev)*sgn
                                        if emit=='before': res.append(Ld(acc,omode)); acc+=v
                                        else: acc+=v; res.append(Ld(acc,omode))
                                    else:
                                        acc+=lowsign*cv(c,base,rev)*sgn
                                out=''.join(res)
                                if seq_dir=='rev': out=out[::-1]
                                add(out)

# ---- per-capital with local lowercase windows ----
def runs(ci):
    rb=[]; j=ci-1
    while j>=0 and chars[j].islower(): rb.append(chars[j]); j-=1
    rb=rb[::-1]
    ra=[]; j=ci+1
    while j<len(chars) and chars[j].islower(): ra.append(chars[j]); j+=1
    k=cap_pos.index(ci); prev=cap_pos[k-1] if k>0 else -1; nxt=cap_pos[k+1] if k+1<len(cap_pos) else len(chars)
    gp=[chars[j] for j in range(prev+1,ci) if chars[j].islower()]
    gn=[chars[j] for j in range(ci+1,nxt) if chars[j].islower()]
    return dict(rb=rb,ra=ra,gp=gp,gn=gn)
RUN={ci:runs(ci) for ci in cap_pos}
for base in (0,1):
    for rev in (False,True):
        for win in ('rb','ra','gp','gn'):
            for use in ('val','cnt'):
                for sign in (-1,1):
                    for omode in ('lo','dig'):
                        res=[]
                        for ci in cap_pos:
                            lw=RUN[ci][win]
                            s=(sum(cv(c,base,rev) for c in lw) if use=='val' else len(lw))
                            res.append(Ld(cv(chars[ci],base,rev)+sign*s,omode))
                        add(''.join(res))

# ---- Vigenere pairing: cap[k] +/- low[k] ----
caps=[c for c in chars if c.isupper()]
lows=[c for c in chars if c.islower()]
for base in (0,1):
    for rev in (False,True):
        for sign in (-1,1):
            for omode in ('lo','dig'):
                for lowset in (lows[:15], lows[-15:], lows[::-1][:15]):
                    res=[Ld(cv(caps[k],base,rev)+sign*cv(lowset[k],base,rev),omode) for k in range(15)]
                    add(''.join(res))

print("scramble candidates (dedup):", len(scr))

# ---- sky candidates ----
CELLS="ehk-bqNEFRUn-"
lets=[c for c in CELLS if c!='-']
sky=set()
for base in (0,1):
    for rev in (False,True):
        sky.add(''.join(str(cv(c,base,rev)) for c in lets))
        sky.add(''.join(str(cv(c,base,rev)) for c in lets[::-1]))
# dashes mapped to literal '-' or '0'
for base in (1,):
    for dashrep in ('-','0',''):
        s=''.join(dashrep if c=='-' else str(ord(c.lower())-96) for c in CELLS)
        sky.add(s)
sky={s for s in sky if len(s)==17}
print("sky candidates (len17):", len(sky), list(sky)[:6])

hits=0; tested=0
for sk in sky:
    for sc in scr:
        tested+=1
        if ok(sc,sk):
            hits+=1; print("!!!! MATCH scramble=",sc," sky=",sk)
print(f"tested {tested} pairs, hits={hits}")
