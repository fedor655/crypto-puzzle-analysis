import base64
from Crypto.Cipher import AES

SEGS = {
    1: ("I2c6TXU/Z1oCKnEQTWZUvg==", b"few_n_far_btween", 16, 16),
    2: ("RWaBo4ChEOM/i+MLy2NUpg==", b"nocturnal_sugars", 12, 20),
    3: ("16GmtUINaYuN7f1RlBO5sQ==", b"colors_on_leaves", 8, 24),
    4: ("7CZlZjwCMGUb/TZm07b9dg==", b"seconds_of_dream", 15, 17),
}
CT = {k: base64.b64decode(v[0]) for k, v in SEGS.items()}
PAD = b"\x08" * 8

def norm(s, keep_case=False):
    s = s.replace(" ", "")
    return s if keep_case else s.lower()

def check_key(seg, key32):
    if len(key32) != 32:
        return False
    ct, iv = CT[seg], SEGS[seg][1]
    p = AES.new(key32, AES.MODE_CBC, iv).decrypt(ct)
    return p[8:16] == PAD

def check(seg, a, b, keep_case_a=False):
    a = norm(a, keep_case_a); b = norm(b)
    la, lb = SEGS[seg][2], SEGS[seg][3]
    if len(a) != la or len(b) != lb:
        return None
    return check_key(seg, (a + b).encode("latin-1"))

if __name__ == "__main__":
    # sanity: the oracle must NOT fire on a random key
    print("sanity random:", check(1, "x"*16, "536531#276755365"))
