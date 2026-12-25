# Fe `bountiful` — 1 ETH compiler-bug bounty

Target: [`fe-lang/bountiful`](https://github.com/fe-lang/bountiful) round 3
(deployed 2026-05-01). Registry `0x71fB6afcD98c5BD611712ad4b8D314EF729aa69D`,
7 challenge contracts, each a 15-puzzle started in the parity-**unsolvable**
state `[1..13,15,14,0]` (`0x0EFDCBA987654321`). A claim pays out only if a
challenge's `isSolved()` returns true — which, with correct 15-puzzle rules, is
unreachable from the start state (wrong parity). The bounty pays for a **defect
in the Fe compiler, a challenge contract, or the registry** that lets an illegal
move through (flipping parity) or otherwise reaches the solved state.

## Result

**No exploitable defect found — proven, not merely searched.** See
[`ANALYSIS.md`](ANALYSIS.md) for the write-up and
[`../NOVEL-FINDINGS.md`](../NOVEL-FINDINGS.md) for the two points the community
had not established (deployed==compile for the unverified contracts; live
registry claim-flow test).

## Tools (`tools/`)

All import a local EVM (`pyrevm`) and run the **compiled** contract bytecode,
which I verified equals the on-chain deployment.

| File | What it does |
|---|---|
| `evmlib.py` | Deploy helpers + a reference 15-puzzle model (board packed 4 bits/cell). |
| `difffuzz.py` | Every first move 0..255 (clean) + raw-calldata edge cases, all 7 contracts vs reference. |
| `fuzz2.py` / `fuzz3.py` | The heavy one: from each board on a random walk, test **all 16 moves on every contract** via EVM snapshots; compare accept/board/solved to reference. `fuzz3.py` takes `SEED` from env. |
| `regtest.py` | Full registry `lock`→`claim` flow with negative (unsolvable → revert) and positive (solved → pays) controls. |

## Reproduce

```bash
# 1. build the pinned compiler
git clone --branch v26.1.0 https://github.com/argotorg/fe
cd fe && cargo build --release -p fe --no-default-features

# 2. compile the challenge contracts
git clone https://github.com/fe-lang/bountiful
cd bountiful/contracts && /path/to/fe build       # produces out/*.runtime.bin

# 3. confirm deployed == compile (diff out/Game.runtime.bin vs eth_getCode)

# 4. run the harnesses (needs: pip install pyrevm eth-utils pycryptodome)
python3 difffuzz.py
SEED=777 python3 fuzz3.py
python3 regtest.py
```
