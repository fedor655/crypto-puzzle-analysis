TRACKS=["fewandfarbetween","thesuffocatingcarrier","thesurrogate","exitlight",
        "ghostmarch","nocturnalsugars","allartmustdie","daylightbrings",
        "hillsoflife","asseenfromafar","thegreatadventure","sequels","secondsofdream"]
for n,t in enumerate(TRACKS,1): print(f"{n:2} {t:22} len={len(t)}")
CELLS="ehk-bqNEFRUn-"
Av=lambda ch: ord(ch.upper())-64
print("\ncell | char | track# (mod13) | title | title[i]")
out=[]
for i,ch in enumerate(CELLS,1):
    if ch=="-":
        n=i; note="dash->pos"
    else:
        v=Av(ch); n=((v-1)%13)+1; note=f"{ch}={v}->mod13={n}"
    t=TRACKS[n-1]
    c=t[i-1] if 1<=i<=len(t) else "?"
    out.append(c)
    print(f"{i:4} | {ch:4} | {n:2} {note:14} | {t:22} | idx{i}='{c}'")
w="".join(out)
print("\nwitness letters(13):",w)
dig="".join(str(Av(c)) for c in w if c.isalpha())
print("digitized:",dig,"len",len(dig))
# examples check
print("\nexample1 cell4 dash -> exitlight[4]=",TRACKS[3][3])
print("example2 cell8 'E'=5 -> ghostmarch[8]=",TRACKS[4][7])
