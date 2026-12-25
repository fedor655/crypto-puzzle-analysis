import base64, itertools
from Crypto.Cipher import AES
IV2=b"nocturnal_sugars"; CT2=base64.b64decode("RWaBo4ChEOM/i+MLy2NUpg==")
def seg2(chess, wonders):
    a=chess.replace(" ",""); b=wonders.replace(" ","").lower()
    if len(a)!=12 or len(b)!=20: return None
    k=(a+b).encode()
    pt=AES.new(k,AES.MODE_CBC,IV2).decrypt(CT2)
    return pt[:8] if pt[8:]==b"\x08"*8 else None

# Roman numeral letters per row (plain letters, overbar ignored for the glyph)
row1="XMMDCCLXXII"   # 11
row2="VCCX"          # 4
row3="XMMLXI"        # 6
# overbarred letters: row1 X,M ; row2 V ; row3 X,M  -> mark positions
over={('r1',0),('r1',1),('r2',0),('r3',0),('r3',1)}

wonders=set()
def addw(s):
    s=s.lower()
    if len(s)==20: wonders.add(s)

rows=[row1,row2,row3]
# pennant directions: right,left,right  -> try reversing per pennant
penn=[False,True,False]  # True=reverse (left)
# triangle directions: down,up,up
# Build base orderings
def build(revmask):
    return "".join(r[::-1] if revmask[i] else r for i,r in enumerate(rows))
import itertools as it
for revmask in it.product([False,True],repeat=3):
    base=build(revmask)  # 21 chars
    # remove each one letter -> 20
    for i in range(len(base)):
        addw(base[:i]+base[i+1:])
# drop overbarred letters (5 of them) -> 16, too short. drop subsets to reach 20 (remove exactly 1)
# remove one overbar letter specifically
flat=[]
for ri,r in enumerate(rows):
    for ci,ch in enumerate(r):
        flat.append((ch, ('r'+str(ri+1),ci) in over))
full="".join(c for c,_ in flat)  # 21
for i in range(21):
    addw(full[:i]+full[i+1:])
# remove one overbarred specifically
ov_idx=[i for i,(c,o) in enumerate(flat) if o]
for i in ov_idx:
    addw(full[:i]+full[i+1:])
# reverse whole thing minus one
rev=full[::-1]
for i in range(21):
    addw(rev[:i]+rev[i+1:])
print("wonders candidates:",len(wonders))

# chess candidates (12 chars, case preserved) - reuse broad set
pieces={'e8':'r','a7':'r','b7':'k','f6':'n','c7':'p','f7':'p','b6':'p','d6':'p','g6':'p',
        'g5':'N','d4':'B','b3':'Q','c3':'P','c2':'K'}
files='abcdefgh'; ranks='12345678'
def ok_(o):
    return {'a1h8':lambda s:(ranks.index(s[1]),files.index(s[0])),
            'a8h1':lambda s:(-ranks.index(s[1]),files.index(s[0])),
            'h8a1':lambda s:(-ranks.index(s[1]),-files.index(s[0])),
            'h1a8':lambda s:(ranks.index(s[1]),-files.index(s[0])),
            'file':lambda s:(files.index(s[0]),ranks.index(s[1])),
            'filerev':lambda s:(files.index(s[0]),-ranks.index(s[1])),
            'rfile':lambda s:(-files.index(s[0]),ranks.index(s[1]))}[o]
chess=set()
nk=[s for s in pieces if pieces[s] not in 'Kk']
for o in ('a1h8','a8h1','h8a1','h1a8','file','filerev','rfile'):
    seq=sorted(nk,key=ok_(o))
    s="".join(pieces[x] for x in seq)
    if len(s)==12:
        chess.add(s); chess.add(s[::-1])
chess=[c for c in chess if len(c)==12]
print("chess candidates:",len(chess))

hits=0; tested=0
for c in chess:
    for w in wonders:
        tested+=1
        if seg2(c,w): hits+=1; print("MATCH!!! chess=%s wonders=%s"%(c,w))
print("tested",tested,"hits",hits)
