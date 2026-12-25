import base64, itertools
from Crypto.Cipher import AES
IV2=b"nocturnal_sugars"; CT2=base64.b64decode("RWaBo4ChEOM/i+MLy2NUpg==")
def seg2(chess, wonders):
    a=chess.replace(" ",""); b=wonders.replace(" ","").lower()
    if len(a)!=12 or len(b)!=20: return None
    k=(a+b).encode()
    pt=AES.new(k,AES.MODE_CBC,IV2).decrypt(CT2)
    return pt[:8] if pt[8:]==b"\x08"*8 else None

# ---- chess (12 chars, case preserved) ----
pieces={'e8':'r','a7':'r','b7':'k','f6':'n','c7':'p','f7':'p','b6':'p','d6':'p','g6':'p',
        'g5':'N','d4':'B','b3':'Q','c3':'P','c2':'K'}
files='abcdefgh'; ranks='12345678'
def order_key(o):
    return {'a1h8':lambda s:(ranks.index(s[1]),files.index(s[0])),
            'a8h1':lambda s:(-ranks.index(s[1]),files.index(s[0])),
            'h8a1':lambda s:(-ranks.index(s[1]),-files.index(s[0])),
            'file':lambda s:(files.index(s[0]),ranks.index(s[1])),
            'filerev':lambda s:(files.index(s[0]),-ranks.index(s[1]))}[o]
chess=set()
nk=[s for s in pieces if pieces[s] not in 'Kk']
allp=list(pieces)
for sel,sq in (('nk',nk),('all',allp)):
    for o in ('a1h8','a8h1','h8a1','file','filerev'):
        seq=sorted(sq,key=order_key(o))
        s="".join(pieces[x] for x in seq)
        if len(s)==12: chess.add(s)
        if len(s)==12: chess.add(s[::-1])
# piece+file (color case on piece letter) for 12 non-king -> 12 chars using file letters, cased by color
for o in ('a1h8','a8h1'):
    seq=sorted(nk,key=order_key(o))
    s="".join((x[0].upper() if pieces[x].isupper() else x[0]) for x in seq)
    if len(s)==12: chess.add(s)
    s2="".join((x[1]) for x in seq)  # ranks
    if len(s2)==12: chess.add(s2)
# front-to-throne: pawns first then pieces, white vs black
chess=[c for c in chess if len(c)==12]
print("chess cands:",len(chess))

# ---- wonders (20 chars) ----
nums=[12772,5210,12061]
ALB1=["fewandfarbetween","thesuffocatingcarrier","thesurrogate","exitlight","ghostmarch",
 "nocturnalsugars","allartmustdie","daylightbrings","hillsoflife","asseenfromafar",
 "thegreatadventure","sequels","secondsofdream"]
ALB2=["ageoflamps","lostandfound","welcometothemansion","effugium","ontheotherside",
 "alone","sevenmiles","theregents"]
wonders=set()
def addw(s):
    s=str(s).replace(" ","").lower()
    if len(s)==20: wonders.add(s)
# digit arrangements
d="".join(str(n) for n in nums)  # 15 digits
for pad in ('0','1','2'):
    addw(d+pad*5); addw(pad*5+d)
# with pennant reversal row2
d2=f"{nums[0]}{str(nums[1])[::-1]}{nums[2]}"
addw(d2+'00000'); addw('00000'+d2)
# (track,pos) letter extraction: split numbers into digit pairs (track 1-13 / 1-9) -> letters, repeat to 20
def extract(album, digits, mode):
    out=[]
    i=0
    while i<len(digits)-1:
        if mode=='2t1p':  # 2-digit track, 1-digit pos
            t=int(digits[i:i+2]); p=int(digits[i+2:i+3]) if i+2<len(digits) else 0; i+=3
        else:  # 1-digit track,1-digit pos
            t=int(digits[i]); p=int(digits[i+1]); i+=2
        if 1<=t<=len(album) and 1<=p<=len(album[t-1]):
            out.append(album[t-1][p-1])
        else:
            return None
    return "".join(out)
for album in (ALB1,ALB2):
    for mode in ('1t1p','2t1p'):
        s=extract(album,d,mode)
        if s: 
            # pad/truncate variants
            if len(s)==20: addw(s)
            addw(s[:20]) ; addw(s.ljust(20,'x'))
print("wonders cands:",len(wonders))
hits=0;tested=0
for c in chess:
    for w in wonders:
        tested+=1
        if seg2(c,w): hits+=1; print("MATCH!!! chess=",c," wonders=",w)
print("tested",tested,"hits",hits)
