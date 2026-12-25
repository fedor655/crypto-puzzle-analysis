from PIL import Image
import numpy as np
im=Image.open('/home/claude/ocp/open-crypto-puzzles/2-mid-prizes/path-to-greatness-treasure-hunt-3ltc/clues/Ship.png').convert('RGBA')
a=np.array(im); R=a[...,0].astype(int); G=a[...,1].astype(int); B=a[...,2].astype(int)
h,w=R.shape; print("size",w,h,"G==B frac",(G==B).mean())
parity=(R&1)
print("plane0 mean",parity.mean())
# block average 8x8
bm=parity.reshape(h//8,8,w//8,8).mean(axis=(1,3))
bm=(255*(bm-bm.min())/(bm.max()-bm.min())).astype(np.uint8)
Image.fromarray(bm).resize((w//8*4,h//8*4),Image.NEAREST).save('/home/claude/work/ship_montage8.png')
# try a few block sizes
for n in (4,6,8,10,12,16):
    H=h//n*n; W=w//n*n
    p=parity[:H,:W]
    b=p.reshape(H//n,n,W//n,n).mean(axis=(1,3))
    b=(255*(b-b.min())/(b.max()-b.min()+1e-9)).astype(np.uint8)
    Image.fromarray(b).resize((W//n*3,H//n*3),Image.NEAREST).save(f'/home/claude/work/montage_n{n}.png')
print("done")
