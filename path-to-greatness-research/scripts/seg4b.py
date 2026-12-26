import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import oracle as O

def test_seg(seg, left, right):
    la, lb = O.SEGMENTS[seg][3]
    key = (O.normalise_answer(la, left) + O.normalise_answer(lb, right)).encode()
    if len(key) != 32: return None
    return O.segment_oracle(seg, key)

S = "s-bcBPEFfJDfeFmksmPOkChDhrgBqjD-i---ffeNB"
chars = list(S)
def L(v): return chr(ord('a') + (v % 26))

cands = {}
def add(name, s):
    if len(s) == 15:
        cands[s] = name

# 0) capitals only (remove lowercase) and variants
caps = [c for c in chars if c.isupper()]
add("caps_only", ''.join(caps).lower())
add("caps_only_up", ''.join(caps))

# gather capitals with structural context
idxs = [i for i,c in enumerate(chars)]
cap_pos = [i for i,c in enumerate(chars) if c.isupper()]
def lowruns():
    # for each capital, lowercase letters in various windows
    data=[]
    for k,ci in enumerate(cap_pos):
        prev = cap_pos[k-1] if k>0 else -1
        nxt  = cap_pos[k+1] if k+1<len(cap_pos) else len(chars)
        before=[chars[j] for j in range(ci-1,-1,-1) if chars[j].islower()]  # contiguous? no, all before until prev cap
        # contiguous run immediately before ci
        run_before=[]
        j=ci-1
        while j>=0 and chars[j].islower():
            run_before.append(chars[j]); j-=1
        run_before=run_before[::-1]
        run_after=[]
        j=ci+1
        while j<len(chars) and chars[j].islower():
            run_after.append(chars[j]); j+=1
        gap_prev=[chars[j] for j in range(prev+1,ci) if chars[j].islower()]
        gap_next=[chars[j] for j in range(ci+1,nxt) if chars[j].islower()]
        data.append(dict(cap=chars[ci], rb=run_before, ra=run_after, gp=gap_prev, gn=gap_next))
    return data
D = lowruns()

def vsum(lst, base): return sum((ord(c.lower())-ord('a'))+base for c in lst)
def cval(c, base): return (ord(c.lower())-ord('a'))+base

for base in (0,1):
    for outbase in (0,1):
        for win in ('rb','ra','gp','gn'):
            for mode in ('val','count'):
                for sign in (-1,+1):
                    for form in ('cap+s','s-cap','cap-s'):
                        res=[]
                        for d in D:
                            s = (vsum(d[win],base) if mode=='val' else len(d[win]))
                            cv = cval(d['cap'],base)
                            if form=='cap+s': v = cv + sign*s
                            elif form=='s-cap': v = sign*s - cv
                            else: v = cv - sign*s
                            res.append(L(v-outbase))
                        add(f"B:{base}{outbase}{win}{mode}{sign}{form}", ''.join(res))

# accumulator frameworks
for base in (0,1):
    for outbase in (0,1):
        for lowsign in (-1,+1):
            for capsign in (-1,+1):
                for emit in ('after','before'):
                    for dash in ('skip','reset'):
                        for seed in ('zero','first'):
                            acc = 0
                            started=False
                            res=[]
                            for c in chars:
                                if c=='-':
                                    if dash=='reset': acc=0
                                    continue
                                if c.isupper():
                                    cv=cval(c,base)
                                    if emit=='before':
                                        res.append(L(acc-outbase)); acc+=capsign*cv
                                    else:
                                        acc+=capsign*cv; res.append(L(acc-outbase))
                                else:
                                    v=cval(c,base)
                                    if seed=='first' and not started:
                                        acc=lowsign*v; started=True
                                    else:
                                        acc+=lowsign*v
                            add(f"acc:{base}{outbase}{lowsign}{capsign}{emit}{dash}{seed}", ''.join(res))

# Caesar-on-capitals: each capital shifted by the single immediately-adjacent lowercase
for base in (0,1):
    for outbase in (0,1):
        for which in ('before1','after1'):
            for sign in (-1,1):
                res=[]
                for d in D:
                    nb = d['rb'][-1] if (which=='before1' and d['rb']) else (d['ra'][0] if (which=='after1' and d['ra']) else None)
                    shift = cval(nb,base) if nb else 0
                    v = cval(d['cap'],base)+sign*shift
                    res.append(L(v-outbase))
                add(f"caesar:{base}{outbase}{which}{sign}", ''.join(res))

SKY = ["58112171456182114","41128165417121185"]
print("scramble candidates:", len(cands), " sky:", len(SKY))
hits=0
for sk in SKY:
    for sc in cands:
        r=test_seg(4,sc,sk)
        if r is not None:
            hits+=1; print("!!! MATCH scramble=",sc,"(",cands[sc],") sky=",sk,"->",r.hex())
print("done, hits=",hits)
# also show the caps_only candidate for the record
print("caps_only =", ''.join(caps).lower())
