"""Segment 3: exhaust every eight-digit `wasd` against the best `ship` strings.

The ship candidates here are the ones the community thread settled on, plus the
one clue 2's decoded instruction points at. Clue 2 decodes to "directions
should be spelled and check THE FIRST", and the line Andrews says over the very
plan that is hidden in Ship.png is "she can stay afloat with THE FIRST FOUR
COMPARTMENTS breached -- but not five". `thefirstfourcompartments` is 24
characters on the nose.

`wasd` is eight characters, so the all-digit space is only 10^8 and can be
closed completely for each ship candidate. Certified by a planted witness.
"""
import itertools
import os
import sys
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from Crypto.Cipher import AES  # noqa: E402
import ptgkit                  # noqa: E402

IV, CT, PAD = ptgkit.SEGMENTS[3][1], ptgkit.CT[3], ptgkit.PAD
WANT = bytes(a ^ b for a, b in zip(PAD, IV[8:]))

SHIPS = [
    "thefirstfourcompartments",      # Andrews' line over this very plan
    "isamathematicalcertainty",
    "btscssimoisiayscaswiiamc",
    "ftmnmwwdtwfedsimoisiaysc",
    "jonathanhydevictorgarber",
    "jbruceismaythomasandrews",
]
SHIPS = [s for s in SHIPS if len(s) == 24]


def work(job):
    ship, first = job
    key = bytearray(b"00000000" + ship.encode())
    key[0] = ord(first)
    new, mode, ct, want = AES.new, AES.MODE_ECB, CT, WANT
    hits, n = [], 0
    digits = [bytes([48 + i]) for i in range(10)]
    for a in digits:
        key[1] = a[0]
        for b in digits:
            key[2] = b[0]
            for c in digits:
                key[3] = c[0]
                for d in digits:
                    key[4] = d[0]
                    for e in digits:
                        key[5] = e[0]
                        for f in digits:
                            key[6] = f[0]
                            for g in digits:
                                key[7] = g[0]
                                n += 1
                                if new(bytes(key), mode).decrypt(ct)[8:] == want:
                                    hits.append((bytes(key)[:8].decode(), ship))
    return hits, n


def main():
    # witness: plant a payload under a known key and re-find it through this path
    probe = "12345678"
    k = (probe + SHIPS[0]).encode()
    ctw = AES.new(k, AES.MODE_CBC, IV).encrypt(os.urandom(8) + PAD)
    assert AES.new(k, AES.MODE_ECB).decrypt(ctw)[8:] == WANT, "ECB path broken"
    print("witness OK; ECB tail test agrees with CBC padding test")

    jobs = [(s, chr(48 + i)) for s in SHIPS for i in range(10)]
    print(f"{len(SHIPS)} ship candidates x 10^8 digit wasd = "
          f"{len(SHIPS) * 10 ** 8:,} pairs")
    nproc = max(1, (os.cpu_count() or 4) - 1)
    tot, hits = 0, []
    with Pool(nproc) as p:
        for h, n in p.imap_unordered(work, jobs):
            tot += n
            hits += h
            for x in h:
                print("*** MATCH ***", x, flush=True)
            print(f"   {tot:,} tested", flush=True)
    print(f"tested {tot:,} pairs, {len(hits)} matches")


if __name__ == "__main__":
    main()
