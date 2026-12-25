import base64, itertools
from Crypto.Cipher import AES
IV1=b"few_n_far_btween"; CT1=base64.b64decode("I2c6TXU/Z1oCKnEQTWZUvg==")
def seg1(a,b):
    k=(a+b).encode()
    if len(k)!=32: return None
    pt=AES.new(k,AES.MODE_CBC,IV1).decrypt(CT1)
    return pt[:8] if pt[8:]==b"\x08"*8 else None

# imagine (16 chars): date written twice, several readings of 19410712 / Pearl Harbor
dates8=set()
for d in ["19410712","12071941","19411207","07121941","12719 41".replace(" ",""),
          "07124119","41071219"]:
    if len(d)==8: dates8.add(d)
# also year+days variants
imagines=set()
for d in dates8:
    imagines.add(d+d)           # written twice
imagines.add("1941071207121941")
imagines.add("1207194119410712")
imagines=[x for x in imagines if len(x)==16]

# beach (16 chars): 15 published pitches -> solfege, one note costs 2 chars
pitches=["A#","F#","B","A#","F#","D#","F","C#","B","C#","A#","A#","F#","B","A#"]
# diatonic degree, do=D#, sol=A#  (D# minor: D# E# F# G# A# B C#)
deg={"D#":1,"F":2,"E#":2,"F#":3,"G#":4,"A#":5,"B":6,"C#":7}
base=[deg[p] for p in pitches]   # 15 single digits
assert all(1<=d<=7 for d in base)
beach=set()
# which note gets the 2-char expansion (the D#5 bend is index5=pos6), expansion variants
for exp_i in range(15):
    for suff in ["#","1","0","b","8","9"]:
        s="".join(str(base[k])+(suff if k==exp_i else "") for k in range(15))
        if len(s)==16: beach.add(s)
# chromatic degree do=1 (semitone+1), 16-char only if fits
semi={"D#":0,"F":2,"F#":3,"G#":5,"A#":7,"B":8,"C#":10,"E#":1}
chrom=[semi[p]+1 for p in pitches]
beach.add("".join(f"{c:x}" for c in chrom)[:16])   # hex-ish
# degrees as-is with a leading/trailing pad
for pad in "0123456789#":
    s="".join(str(d) for d in base)+pad
    if len(s)==16: beach.add(s)
    s2=pad+"".join(str(d) for d in base)
    if len(s2)==16: beach.add(s2)
# letter-name solfege syllables first letter (d r m f s l t)
syl={"D#":"d","F":"r","F#":"m","G#":"f","A#":"s","B":"l","C#":"t"}
ss="".join(syl[p] for p in pitches)   # 15 letters
for pad in "drmfslt#0":
    if len(ss+pad)==16: beach.add(ss+pad)
beach=[b for b in beach if len(b)==16 and b.isascii()]

print("imagine:",len(imagines),"beach:",len(beach),"pairs:",len(imagines)*len(beach))
hits=0
for a in imagines:
    for b in beach:
        r=seg1(a,b)
        if r: hits+=1; print("MATCH!!",a,b,r.hex())
print("hits",hits)
