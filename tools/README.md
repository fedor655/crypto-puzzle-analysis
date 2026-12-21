# tools/ — the fast segment sweeper

## `ptgbrute.c`

A single-file AES-NI + OpenMP sweeper for the four Path to Greatness segments.
Each segment is one AES-256-CBC block whose key is the two clue answers
concatenated to exactly 32 bytes; the key is right when the decrypted block ends
in PKCS#7 padding `08 08 08 08 08 08 08 08` (false-positive rate 2⁻⁶⁴). Because
the block is single, CBC reduces to `AES_dec(ct) XOR iv`, so each test is one
AES-256 decrypt and one 64-bit compare.

Measured here: **~3.5 × 10⁸ keys/s on one desktop CPU** (16 threads, Ryzen-class),
about 80× the community CPU harness (4.2 M/s) and within an order of magnitude of
their RTX 5080 run (3 G/s) — on a laptop with no GPU code at all.

### Build

```
gcc -O3 -maes -msse4.1 -fopenmp -o tools/ptgbrute.exe tools/ptgbrute.c
```

(`.exe` files are git-ignored; rebuild from source.)

### Use

```
ptgbrute.exe --seg N --left L.txt [--left L2.txt ...] \
                     --right R.txt [--right R2.txt ...] \
                     [--witness LEFT RIGHT] [--threads T] [--progress 1]
```

- Repeated `--left` / `--right` files form a **word product**: their words are
  concatenated, and only combinations whose total length is the side's exact
  width (seg 1: 16+16, seg 2: 12+20, seg 3: 8+24, seg 4: 15+17) are generated.
  This streams a billion-string phrase space from a 300 k-word list with no disk
  and no RAM blow-up — the smaller side is materialised, the larger streamed.
- `--witness LEFT RIGHT` replaces the real ciphertext with one encrypted under
  that exact pair, so the run **must** report `HIT LEFT | RIGHT`. The witness must
  be a pair the lists actually generate, which proves this run's own code path
  (list loading, length filter, key assembly, AES) reaches both answers. Trust a
  zero only behind a passing witness.

### Certification

`scripts/run_queue.py` runs every sweep twice: a witness run (planted pair that
lives inside the swept lists, must be re-found) then the real run. Results append
to the sweep log. A nonzero real hit is flagged for re-check against the
upstream `tools/oracle.py`.

## What this newly covers

The published campaigns (~5.7 × 10¹² pairs) swept each segment's hard half over
structural, track-letter, melody and direction spaces. The sweeper here adds the
region none of them enumerated: **free English phrase space** on the asymmetric
segments, where one half is small (seg 4 scramble = 24 direction orders; seg 3
wasd pinned to the motivated readings), so the other half can be every one-, two-
or three-word English string of the exact width. The two fragments that look
real in this hunt (`writemysongsabout`, `enterthenight`) are English, so this is
the gap worth closing.
