# Path to Greatness — independent cross-checks (supplementary)

These are independent re-derivations made from the **lossy clue JPEGs**, before I
saw this repo's native-texture work. **Where they overlap, the repo's main
findings (native lossless textures in `findings/native_textures/`) supersede
anything here.** Kept only as reproducible cross-checks and as a self-contained
AES oracle harness.

What agrees with the main repo (independent confirmation):
- `scramble` rule "capital +, lower −" → readings tested, **0 matches** (matches finding #4).
- `sky` = `58112171456182114` by length (matches finding #2); the certified
  clue-8 track rule reproduces both author examples but yields 11 chars, not 17.
- The three Roman-numeral letters total 21 vs a 20-char `wonders` (the "+1" clue, finding #15).
- Every lock needs two readings right at once with no per-half feedback.

⚠️ **Where this is INFERIOR / possibly wrong — defer to the main repo:**
- `ship-parity-visualization/` is an 8×8 block-average of `Ship.png`'s red-LSB
  parity plane **from the lossy JPEG**. I read it as "two portraits + a liner's
  bow." The repo's native-texture read instead finds **deck-plan labels
  (`SALOON`, `DECK`)** and confirms the payload is a picture, not text
  (red-LSB density 0.25). **Trust the native-texture read; treat the images here
  as a raw visualization only — my "portraits" interpretation is likely a
  block-averaging artifact of the deck plan.** Flagged for reconciliation.
- `chess`: I enumerated FEN piece-letter orderings; the main repo has the
  pixel-exact position and the stronger `Ng5Bd4Qb3Kc2` candidate (finding #14).

`tools/` — self-contained Python (needs `pycryptodome`): `h.py` re-implements the
AES segment oracle (verified vs a planted witness); `seg1/2/4*.py` cross `imagine`/
`beach`, `chess`/`wonders`, `scramble`/`sky` readings; `ship.py` is the parity
recovery above; `sky.py` reproduces the clue-8 examples.
