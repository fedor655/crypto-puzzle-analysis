# New contribution: Fe `bountiful` (1 ETH) — not previously covered in this repo

This folder adds analysis of a catalogue target the rest of the repo doesn't
touch: the **Fe compiler-bug bounty** `fe-lang/bountiful` (1 ETH). It is the one
"pure-skill, non-brute-force" target in the catalogue.

**Result: no exploitable defect — proven, not merely searched.** Honest: this is
a negative result, not a solve/claim.

The genuinely new pieces (⭐):

1. ⭐ **The two Sourcify-unverified contracts are confirmed == the published
   source.** I built `fe v26.1.0`, compiled, and compared my runtime bytecode to
   the **on-chain** bytecode (Etherscan) by distinctive function-body windows:
   `GameBitboard` (`0x5E98…50b06`) windows land in my compile at hex offsets 602
   and 1506; `GameTrait` (`0x85b4…ccFE`) at 574 and 1476 (a control substring
   correctly absent on-chain too). → "unverified on Sourcify" is a metadata
   quirk, not a bytecode difference. Reproducible SHA-256 of all 8 runtime
   blobs are in `ANALYSIS.md`.

2. ⭐ **Live registry claim-flow test** (`tools/regtest.py`): negative control —
   unsolvable game → `claim` reverts (`InvalidClaim`, code 5); positive control —
   a solved board → `claim` **pays out**. The registry pays iff `isSolved()==true`;
   the gas-forwarding `raw_call` is not a usable reentrancy.

3. ⭐ **Cross-reference vs fe's own post-26.1.0 bug fixes** (changelog through
   26.7.0): the real 26.1.0 codegen bugs are lost writes to *packed storage
   fields* and a `StoragePackedArray` out-of-bounds; audited all 7 games + the
   registry — none uses those patterns (every board cell is a full-word slot;
   indices bounded 0..15).

4. **Differential fuzzing beyond the author's suite** (`tools/difffuzz.py`,
   `fuzz2/3.py`): from each board on a random walk, every one of 16 moves on all 7
   contracts via EVM snapshots — >450k transitions, zero divergence.

See `README.md` for reproduction and `ANALYSIS.md` for the full write-up.
