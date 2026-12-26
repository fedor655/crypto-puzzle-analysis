import sys, os, itertools
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import oracle as O

def test_seg(seg, left, right):
    la, lb = O.SEGMENTS[seg][3]
    key = (O.normalise_answer(la, left) + O.normalise_answer(lb, right)).encode()
    if len(key) != 32: return None
    return O.segment_oracle(seg, key)

def Lc(v): return chr(ord('a') + (v % 26))

# ============ SEGMENT 2: chess (12) x wonders (20) ============
# Board pieces: (file,rank,letter-with-case FEN)
pieces = [
 ('e',8,'r'),('a',7,'r'),('b',7,'k'),('c',7,'p'),('f',7,'p'),
 ('b',6,'p'),('d',6,'p'),('f',6,'n'),('g',6,'p'),
 ('g',5,'N'),('d',4,'B'),('b',3,'Q'),('c',3,'P'),('c',2,'K')]
files='abcdefgh'
def order_key(p, mode):
    f,r,l = p
    fi=files.index(f)
    if mode=='rank_desc_file_asc': return (-r, fi)
    if mode=='rank_asc_file_asc':  return (r, fi)
    if mode=='file_asc_rank_desc': return (fi, -r)
    if mode=='file_asc_rank_asc':  return (fi, r)
    if mode=='rank_desc_file_desc':return (-r,-fi)
    if mode=='rank_asc_file_desc': return (r,-fi)
chess_cands=set()
modes=['rank_desc_file_asc','rank_asc_file_asc','file_asc_rank_desc','file_asc_rank_asc','rank_desc_file_desc','rank_asc_file_desc']
# drop sets to go 14->12: drop both kings; drop 2 pawns; drop nothing(14) won't be len12
drop_options=[]
kings=[p for p in pieces if p[2] in 'kK']
pawns_b=[p for p in pieces if p[2]=='p']
drop_options.append(set(id(k) for k in kings))         # drop both kings
# drop each pair of pawns? too many; just drop kings, or drop king+one extreme. Keep simple: kings, and also "keep all but take first/last 12"
for mode in modes:
    srt=sorted(pieces, key=lambda p: order_key(p,mode))
    s=''.join(p[2] for p in srt)             # 14 chars
    chess_cands.add(s[:12]); chess_cands.add(s[-12:])
    chess_cands.add(s[:12][::-1]); chess_cands.add(s[-12:][::-1])
    # drop kings version
    srt2=[p for p in srt if p[2] not in 'kK']
    s2=''.join(p[2] for p in srt2)           # 12 chars
    chess_cands.add(s2); chess_cands.add(s2[::-1])
    # swap-case variant (in case color convention reversed)
    chess_cands.add(s2.swapcase())
# keep only len 12
chess_cands={c for c in chess_cands if len(c)==12}

# wonders candidates (20)
nums=['12772','5210','12061']
wonder_cands=set()
for perm in itertools.permutations(nums):
    j=''.join(perm)                     # 14 digits
    # pad to 20 with pictogram-ish letters? try simple: can't reach 20 cleanly; try digit-only won't be 20
# Roman forms
romans={'12772':'xmmdcclxxii','5210':'vccx','12061':'xmmlxi'}
for perm in itertools.permutations(nums):
    rj=''.join(romans[n] for n in perm)
    if len(rj)==20: wonder_cands.add(rj)      # 11+4+6=21 -> no
# try number perms joined w/ separators to len20
for perm in itertools.permutations(nums):
    for sep in ['','-','_','0','1']:
        s=sep.join(perm)
        if len(s)==20: wonder_cands.add(s)
# try each number repeated / interleaved to 20 (weak)
for perm in itertools.permutations(nums):
    base=''.join(perm)
    wonder_cands.add((base+base)[:20])
    wonder_cands.add((base*2)[:20])
wonder_cands={c for c in wonder_cands if len(c)==20}

print("chess cands:",len(chess_cands)," wonder cands:",len(wonder_cands))
h2=0
for c in chess_cands:
    for w in wonder_cands:
        if test_seg(2,c,w) is not None:
            h2+=1; print("!!! SEG2 MATCH chess=",c," wonders=",w)
print("seg2 pairs tested:", len(chess_cands)*len(wonder_cands)," hits=",h2)

# ============ SEGMENT 4: scramble (15) x sky (17) ============
S="s-bcBPEFfJDfeFmksmPOkChDhrgBqjD-i---ffeNB"
chars=list(S)
cap_pos=[i for i,c in enumerate(chars) if c.isupper()]
def cval(c,b): return (ord(c.lower())-ord('a'))+b
scr=set()
# windows including cumulative-from-start and both-adjacent
for b in (0,1):
 for ob in (0,1):
  for sign in (-1,1):
   for win in ('cumbefore','bothadj','gapprev','gapnext','runbefore','runafter'):
    res=[]
    for k,ci in enumerate(cap_pos):
        prev=cap_pos[k-1] if k>0 else -1
        nxt=cap_pos[k+1] if k+1<len(cap_pos) else len(chars)
        if win=='cumbefore': lw=[chars[j] for j in range(0,ci) if chars[j].islower()]
        elif win=='gapprev': lw=[chars[j] for j in range(prev+1,ci) if chars[j].islower()]
        elif win=='gapnext': lw=[chars[j] for j in range(ci+1,nxt) if chars[j].islower()]
        elif win=='bothadj':
            lw=[]; j=ci-1
            while j>=0 and chars[j].islower(): lw.append(chars[j]); j-=1
            j=ci+1
            while j<len(chars) and chars[j].islower(): lw.append(chars[j]); j+=1
        elif win=='runbefore':
            lw=[]; j=ci-1
            while j>=0 and chars[j].islower(): lw.append(chars[j]); j-=1
        else:
            lw=[]; j=ci+1
            while j<len(chars) and chars[j].islower(): lw.append(chars[j]); j+=1
        s=sum(cval(c,b) for c in lw)
        res.append(Lc(cval(chars[ci],b)+sign*s-ob))
    if len(res)==15: scr.add(''.join(res))
# reversed-string accumulator
for b in (0,1):
 for ob in (0,1):
  for low in (-1,1):
   for cap in (-1,1):
    for seq in (chars, chars[::-1]):
     acc=0; res=[]
     for c in seq:
        if c=='-': continue
        if c.isupper(): acc+=cap*cval(c,b); res.append(Lc(acc-ob))
        else: acc+=low*cval(c,b)
     if len(res)==15: scr.add(''.join(res) if seq is chars else ''.join(res)[::-1])
# capitals-only and simple
scr.add(''.join(c for c in chars if c.isupper()).lower())

# sky candidates: many digit encodings, filter len 17
letters=[c for c in S if False]
CELLS="ehk-bqNEFRUn-"
lets=[c for c in CELLS if c!='-']
sky=set()
def enc(letter, b): return str((ord(letter.lower())-ord('a'))+b)
for b in (0,1):
    sky.add(''.join(enc(c,b) for c in lets))
    sky.add(''.join(enc(c,b) for c in lets)[::-1])
# a=1 reversed order of letters
sky.add(''.join(str(ord(c.lower())-96) for c in lets[::-1]))
# with dashes as '0' at their cell positions
tmp=''
for c in CELLS:
    tmp += '0' if c=='-' else str(ord(c.lower())-96)
sky.add(tmp)
sky={s for s in sky if len(s)==17}

print("scr cands:",len(scr)," sky cands:",len(sky))
h4=0
for sc in scr:
    for sk in sky:
        if test_seg(4,sc,sk) is not None:
            h4+=1; print("!!! SEG4 MATCH scramble=",sc," sky=",sk)
print("seg4 pairs tested:", len(scr)*len(sky)," hits=",h4)
