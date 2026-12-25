# Bountiful (Fe 1 ETH bounty) — independent security analysis

**Target:** `fe-lang/bountiful` round 3 (deployed 2026-05-01), registry
`0x71fB6afcD98c5BD611712ad4b8D314EF729aa69D`, 7 challenge contracts, each a
15‑puzzle started in the parity‑unsolvable state `[1..13,15,14,0]`. A claim
requires making a challenge's `isSolved()` return true.

**Method:** built the pinned compiler `fe v26.1.0` from source, compiled all
contracts, verified the output against the chain, then differential‑tested the
compiled bytecode far harder than the project's own fuzzer.

## Result: no exploitable miscompilation found

### 1. The compiled bytecode equals what is deployed on mainnet
- My `Game.runtime.bin` is **byte‑identical** to the deployed, Sourcify‑verified
  `Game` (`0x046a…4623`).
- The two **Sourcify‑unverified** contracts were checked directly against the
  deployed bytecode (Etherscan HTML), by distinctive function‑body windows:
  - `GameBitboard` (`0x5E98…50b06`): deployed windows found in my compile at
    hex offsets **602** and **1506**.
  - `GameTrait` (`0x85b4…ccFE`): deployed windows found at offsets **574** and
    **1476**; a control substring absent from my compile was correctly absent
    on‑chain too.
- Conclusion: **all 7 deployed challenge contracts == the clean fe 26.1.0
  compile.** "Unverified on Sourcify" is a metadata/CBOR quirk, not a bytecode
  difference. (This resolves the repo analyst's open lead #3.)

### 2. Differential fuzzing — zero exploitable divergence
Harness: `pyrevm` local EVM, a dummy lock validator, each game on the unsolvable
board, vs a reference 15‑puzzle model.
- **Every first move** `index 0..255` (clean ABI encoding) on all 7 — matches
  reference accept/board/solved exactly.
- **Raw‑calldata edge cases** the project's fuzzer never tries: selector‑only,
  truncated argument (1/2/4/8/16/31 bytes), oversized/trailing bytes, dirty
  high bits with a legal low nibble — all behave identically to a correct
  contract (short calldata reverts; dirty high bits revert).
- **All‑moves‑from‑every‑board** walk: from each board along a random legal
  walk, test **all 16 moves on every contract** via EVM snapshots and compare to
  reference — **>450,000 transitions across 2 seeds, zero anomalies**, no board
  divergence, no wrongly‑accepted illegal move, `isSolved()` never true.

### 3. Registry logic is sound
`claim(challenge)` closes the challenge (checks‑effects‑interactions), then calls
`challenge.isSolved()` and only pays on `true`. The payout `raw_call` forwards
all gas (a reentrancy surface), but the challenge is already closed and
re‑entering `claim` for the same challenge hits `!is_open`; other challenges
still each require a genuine `isSolved()==true`. `register`/`withdraw` are
admin‑gated. No path pays out without a genuinely solved game.

### 4. Cross-referenced against fe's own post-26.1.0 bug fixes
The fe changelog (now 26.7.0) lists real codegen bugs present in 26.1.0 and
fixed later — notably **lost writes to packed storage fields** through
projections/`yield`, `if let`/`match` on a packed field, or `&&`-guarded
projections (#1933, #1984, #1988, #1995), and **StoragePackedArray writing
outside the array** for large indices (#1948). I audited all 7 game variants
and the registry against these: every board stores each cell as a **full-word
slot** (`[u256;16]`, `[[u256;4];4]`, `StorageMap<u256,u256>`) or a single whole
`u256` (bitboard/monadic). None uses a partially-written packed Fe-struct field,
a `mut` pattern binding on a packed field, an `if let`/`match` on a projection of
a packed storage field, a StoragePackedArray, or a stored enum with a corruptible
tag — and move indices are bounded 0..15, so no large-index wrap. **The contracts
do not exercise any of these known 26.1.0 codegen bugs in an exploitable way.**

## Bottom line
Under fe v26.1.0, the deployed Bountiful contracts faithfully implement correct
15‑puzzle semantics. No compiler miscompilation is reachable via `moveField`,
`getBoard`, `isSolved`, raw calldata, or the registry flow, across the vectors
tested. This is a well‑evidenced **negative** result (consistent with round 2
surviving ~3 years unsolved): if a bug exists it is in a code path these
contracts do not exercise in an exploitable way, i.e. it would need a different
construct or a compiler‑internal defect not exposed here.

## Reproduce
- Build: `cargo build --release -p fe --no-default-features` (fe @ v26.1.0),
  then `fe build` in `contracts/`.
- Confirm bytecode equivalence: compare `out/*.runtime.bin` to on‑chain
  `eth_getCode` for the 7 addresses.
- Fuzz: the `pyrevm` harness (deploy DummyLockValidator + games on
  `0x0EFDCBA987654321`, differential all‑16‑moves walk vs the reference model).

*No transaction was broadcast and no key or seed was produced; this is read‑only
analysis.*
