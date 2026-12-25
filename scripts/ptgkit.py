"""Fast independent re-implementation of the Path to Greatness segment oracle.

Transcribed from the published scheme (clues/computer_screen.jpg) exactly as the
repo's tools/oracle.py records it. Verified against that oracle's selftest logic
by the synthetic-witness check in selftest() below.
"""
import base64
from Crypto.Cipher import AES

SEGMENTS = {
    1: ("I2c6TXU/Z1oCKnEQTWZUvg==", b"few_n_far_btween", (1, 6), (16, 16)),
    2: ("RWaBo4ChEOM/i+MLy2NUpg==", b"nocturnal_sugars", (4, 5), (12, 20)),
    3: ("16GmtUINaYuN7f1RlBO5sQ==", b"colors_on_leaves", (3, 7), (8, 24)),
    4: ("7CZlZjwCMGUb/TZm07b9dg==", b"seconds_of_dream", (2, 8), (15, 17)),
}
CT = {i: base64.b64decode(v[0]) for i, v in SEGMENTS.items()}
PAD = b"\x08" * 8


def norm(clue_id, s):
    s = s.replace(" ", "")
    return s if clue_id == 4 else s.lower()


def test_pair(seg, left, right):
    """True if this pair of answers opens the segment."""
    ca, cb = SEGMENTS[seg][2]
    k = (norm(ca, left) + norm(cb, right)).encode()
    if len(k) != 32:
        return False
    return AES.new(k, AES.MODE_CBC, SEGMENTS[seg][1]).decrypt(CT[seg])[8:] == PAD


def sweep(seg, lefts, rights, report=None):
    """Cross two candidate lists. Returns list of hits."""
    ca, cb = SEGMENTS[seg][2]
    la, lb = SEGMENTS[seg][3]
    iv, ct = SEGMENTS[seg][1], CT[seg]
    L = [norm(ca, x) for x in lefts]
    L = [x for x in L if len(x) == la]
    R = [norm(cb, x) for x in rights]
    R = [x for x in R if len(x) == lb]
    hits = []
    n = 0
    new = AES.new
    for a in L:
        pa = a.encode()
        for b in R:
            n += 1
            if new(pa + b.encode(), AES.MODE_CBC, iv).decrypt(ct)[8:] == PAD:
                hits.append((a, b))
    if report is not None:
        report["tested"] = n
        report["lefts"] = len(L)
        report["rights"] = len(R)
    return hits


def selftest():
    """Plant a known payload, re-find it, and confirm neighbours are rejected."""
    key = b"a" * 16 + b"b" * 16
    saved = CT[1]
    CT[1] = AES.new(key, AES.MODE_CBC, SEGMENTS[1][1]).encrypt(b"PAYLOAD!" + PAD)
    ok = test_pair(1, "a" * 16, "b" * 16)
    fp = sum(test_pair(1, "a" * 15 + chr(99 + i % 20), "b" * 16) for i in range(200))
    CT[1] = saved
    # length filter must reject
    bad = test_pair(1, "a" * 15, "b" * 16)
    print(f"selftest: witness refound={ok}  false_positives={fp}  short_rejected={not bad}")
    return ok and fp == 0 and not bad


if __name__ == "__main__":
    import sys
    sys.exit(0 if selftest() else 1)
