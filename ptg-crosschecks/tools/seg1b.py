import base64
from Crypto.Cipher import AES
IV1=b"few_n_far_btween"; CT1=base64.b64decode("I2c6TXU/Z1oCKnEQTWZUvg==")
def seg1(a,b):
    k=(a+b).encode()
    if len(k)!=32: return None
    pt=AES.new(k,AES.MODE_CBC,IV1).decrypt(CT1)
    return pt[:8] if pt[8:]==b"\x08"*8 else None

# pitches with octave
notes=[('A#',5),('F#',5),('B',5),('A#',5),('F#',5),('D#',5),('F',5),('C#',5),
       ('B',4),('C#',5),('A#',4),('A#',5),('F#',5),('B',5),('A#',5)]
# semitone index (C=0)
semi={'C':0,'C#':1,'D':2,'D#':3,'E':4,'F':5,'F#':6,'G':7,'G#':8,'A':9,'A#':10,'B':11}
absidx=[semi[n]+12*o for n,o in notes]
# diatonic degree D# minor (D# E# F# G# A# B C#) do=1
dmin={'D#':1,'F':2,'E#':2,'F#':3,'G#':4,'A#':5,'B':6,'C#':7}
deg=[dmin[n] for n,o in notes]
# chromatic from D# (do=1)
chro=[((semi[n]-semi['D#'])%12)+1 for n,o in notes]  # 1..12
# semitones from first note A#
fromfirst=[(semi[n]-semi['A#'])%12 for n,o in notes]  # 0..11

imagines=set()
for base in ["19410712","12071941","19411207","07121941"]:
    imagines.add(base+base)
imagines.add("1941071207121941"); imagines.add("1207194119410712")
imagines=[x for x in imagines if len(x)==16]

beach=set()
def addb(s):
    if len(s)==16 and s.isascii(): beach.add(s)
# diatonic (15) + expansions
for i in range(15):
    for suf in ['#','b','0','1','8','9','^','+','-']:
        addb("".join(str(deg[k])+(suf if k==i else '') for k in range(15)))
# chromatic hex (15 single hex) + 1 pad or 1 expansion
hexmap="0123456789abcdef"
ch_hex="".join(hexmap[c] for c in chro)  # 15 chars
for pad in "0123456789abcdef#":
    addb(ch_hex+pad); addb(pad+ch_hex)
# chromatic hex from-first
ff_hex="".join(hexmap[c] for c in fromfirst)
for pad in "0123456789ab#":
    addb(ff_hex+pad); addb(pad+ff_hex)
# chromatic decimal with two-digit for >=10 -> length varies; take those ==16
cd="".join(str(c) for c in chro)
if len(cd)==16: addb(cd)
# abs index mod something
# octave+degree: degree with octave digit for the 3 low notes
low=[8,10,7]  # indices below do (C#5,B4,A#4)? use octave: mark notes in octave 4
mk="".join(str(deg[k])+("v" if notes[k][1]==4 else "") for k in range(15))
addb(mk)
# letter solfege first letters d r m f s l t (+1 expansion)
syl={1:'d',2:'r',3:'m',4:'f',5:'s',6:'l',7:'t'}
ss="".join(syl[d] for d in deg)  # 15
for pad in "drmfslt#0":
    addb(ss+pad); addb(pad+ss)
beach=[b for b in beach if len(b)==16]
print("imagines",len(imagines),"beach",len(beach),"pairs",len(imagines)*len(beach))
hits=0
for a in imagines:
    for b in beach:
        if seg1(a,b): hits+=1; print("MATCH!!",a,b)
print("hits",hits)
