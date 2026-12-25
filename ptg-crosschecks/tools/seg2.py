# My own code. Segment 2 oracle (clue4 chess + clue5 wonders), fe-free.
import base64, itertools
from Crypto.Cipher import AES
IV2=b"nocturnal_sugars"; CT2=base64.b64decode("RWaBo4ChEOM/i+MLy2NUpg==")
def seg2(chess, wonders):
    # chess case preserved, wonders lowercased, spaces removed
    a=chess.replace(" ",""); b=wonders.replace(" ","").lower()
    if len(a)!=12 or len(b)!=20: return None
    k=(a+b).encode()
    if len(k)!=32: return None
    pt=AES.new(k,AES.MODE_CBC,IV2).decrypt(CT2)
    return pt[:8] if pt[8:]==b"\x08"*8 else None

# ---- chess board (from image transcription) ----
# FEN 4r1k1p1/pp3np1/8/6N1/3B4/1QP5/2K5/8  (white bottom, rank8 top)
# squares a1..h8. Build piece map.
board={}
# rank8: e8=r, g8=k, ...  wait use the transcription grid:
grid={
 'e8':'r','g8':'k',
 'a7':'p','b7':'p','f7':'n','g7':'p',   # black Ra7? transcription says Ra7,Kb7 ... re-check below
}
# Use README fact: black Re8, Ra7, Kb7, Nf6, pawns c7 f7 b6 d6 g6; white Ng5, Bd4, Qb3, Pc3, Kc2
pieces={
 'e8':'r','a7':'r','b7':'k','f6':'n','c7':'p','f7':'p','b6':'p','d6':'p','g6':'p',  # black lowercase
 'g5':'N','d4':'B','b3':'Q','c3':'P','c2':'K',  # white uppercase
}
files='abcdefgh'; ranks='12345678'
def sq_order(order):
    sqs=list(pieces.keys())
    if order=='a1h8': key=lambda s:(ranks.index(s[1]),files.index(s[0]))
    elif order=='a8h1': key=lambda s:(-ranks.index(s[1]),files.index(s[0]))
    elif order=='file': key=lambda s:(files.index(s[0]),ranks.index(s[1]))
    elif order=='rank8to1': key=lambda s:(-ranks.index(s[1]),files.index(s[0]))
    else: key=lambda s:s
    return sorted(sqs,key=key)

chess_cands={}
def addc(s,t):
    if len(s)==12: chess_cands.setdefault(s,t)
# piece letters only (12 pieces incl 2 kings? that's 14). Exclude kings -> 12
non_king=[s for s in pieces if pieces[s] not in 'Kk']
for order in ('a1h8','a8h1','file','rank8to1'):
    seq=[s for s in sq_order(order) if pieces[s] not in 'Kk']
    addc("".join(pieces[s] for s in seq),"pieces12|"+order)
    # reversed
    addc("".join(pieces[s] for s in seq[::-1]),"pieces12rev|"+order)
# all 14 piece letters minus 2 (various) -> keep only len12 handled above
# piece+file or piece+rank for 6 pieces? skip; focus on letter seqs
# also: files of the 12 non-king pieces (lowercase letters a-h) with case by color
for order in ('a1h8','a8h1'):
    seq=[s for s in sq_order(order) if pieces[s] not in 'Kk']
    s="".join((s[0].upper() if pieces[s].isupper() else s[0]) for s in seq)
    addc(s,"files12|"+order)
print("chess candidates:",len(chess_cands))

# ---- wonders (20 chars) ----
# numbers 12772, 5210, 12061 ; 6 pictograms ; (track,letter) or geo
nums=[12772,5210,12061]
wonders_cands={}
def addw(s,t):
    s=s.replace(" ","").lower()
    if len(s)==20: wonders_cands.setdefault(s,t)
# concat digits (15 digits -> not 20). pad?
alldig="".join(str(n) for n in nums)  # 12772 5210 12061 = 15 digits
addw(alldig.ljust(20,'0'),"digits-pad0")
# (track,letter) pairs: split each number into track(1-13)+pos
# 12772 -> 1,2,7,7,2 or 12,7,7,2 ... produce letters from album then concat
TRACKS=["fewandfarbetween","thesuffocatingcarrier","thesurrogate","exitlight",
 "ghostmarch","nocturnalsugars","allartmustdie","daylightbrings","hillsoflife",
 "asseenfromafar","thegreatadventure","sequels","secondsofdream"]
# many unknown rebus readings -> we can't enumerate meaningfully without icon IDs
# try: geography initials / common 20-char strings as placeholders (will likely fail)
print("wonders candidates:",len(wonders_cands))

hits=0; tested=0
for c in chess_cands:
    for w in wonders_cands:
        tested+=1
        if seg2(c,w): hits+=1; print("MATCH!!",c,chess_cands[c],"|",w,wonders_cands[w])
print("tested",tested,"hits",hits)
# show the chess candidates for inspection
for s,t in chess_cands.items(): print("  chess:",s,t)
