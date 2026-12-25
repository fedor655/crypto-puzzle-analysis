import sys, base64
sys.path.insert(0, 'tools')
from Crypto.Cipher import AES
# segment ciphertexts & IVs from the author's scheme
SEG = {
 1:("I2c6TXU/Z1oCKnEQTWZUvg==", b"few_n_far_btween"),
 2:("RWaBo4ChEOM/i+MLy2NUpg==", b"nocturnal_sugars"),
 3:("16GmtUINaYuN7f1RlBO5sQ==", b"colors_on_leaves"),
 4:("7CZlZjwCMGUb/TZm07b9dg==", b"seconds_of_dream"),
}
CT = {k:base64.b64decode(v[0]) for k,v in SEG.items()}
def seg_oracle(i, key32):
    if len(key32)!=32: return None
    pt = AES.new(key32, AES.MODE_CBC, SEG[i][1]).decrypt(CT[i])
    if pt[8:]!=b"\x08"*8: return None
    return pt[:8]
def test4(scramble, sky):
    # scramble lowercased(15), sky lowercased(17)
    k=(scramble+sky).encode()
    if len(k)!=32: return None
    return seg_oracle(4,k)
if __name__=='__main__':
    # witness: craft a key, encrypt, confirm the oracle re-finds it
    import os
    key=os.urandom(32); known=b"WITNESSX"
    ct=AES.new(key,AES.MODE_CBC,SEG[4][1]).encrypt(known+b"\x08"*8)
    CT[4]=ct
    print("witness re-found:", seg_oracle(4,key)==known)
