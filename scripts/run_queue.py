"""Certified sweep queue for tools/ptgbrute2.exe.

For each job: pick a witness pair whose left word is in the left list and whose
right word is a real concatenation of words actually present in the right lists
(one per --right file, lengths summing to the segment's right width). Run the
sweeper in --witness mode first; it replaces the ciphertext with one encrypted
under that pair, so the run MUST report exactly that hit, proving this job's own
code path reaches both sides. Only then run the real sweep. Append all of it to
results.log; flag any nonzero real hit loudly.

Usage: python scripts/run_queue.py [job1 job2 ...]   (default: all)
"""
import os
import subprocess
import sys
import time

SEG_WIDTH = {1: (16, 16), 2: (12, 20), 3: (8, 24), 4: (15, 17)}
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
BIN = os.path.join(ROOT, "tools", "ptgbrute2.exe")
S = r"C:\Users\semin\AppData\Local\Temp\claude\s\678291005131\scratchpad\sweeps"
D = r"C:\Users\semin\AppData\Local\Temp\claude\s\678291005131\scratchpad\upstream_dl"
LOG = os.path.join(S, "results.log")
os.makedirs(os.path.join(S, "logs"), exist_ok=True)

ALPHA = os.path.join(D, "words_alpha.txt")
G10K = os.path.join(D, "google10k.txt")


def by_len(path):
    d = {}
    for w in open(path, encoding="utf-8", errors="ignore"):
        w = w.strip()
        if w and w.isascii():
            d.setdefault(len(w), w)
    return d


_cache = {}


def first_word(path, length):
    if path not in _cache:
        _cache[path] = by_len(path)
    return _cache[path].get(length)


def pick_right_witness(right_paths, width):
    """One real word per right file, lengths summing to width."""
    n = len(right_paths)
    # simple split: as even as possible, adjust until every piece has a word
    base = width // n
    lens = [base] * n
    lens[-1] = width - base * (n - 1)
    # try to find words of these lengths; nudge if missing
    for attempt in range(200):
        words = [first_word(p, l) for p, l in zip(right_paths, lens)]
        if all(words):
            return "".join(words), lens
        # move one unit from a satisfied slot to a missing one
        miss = [i for i, w in enumerate(words) if not w]
        src = [i for i, w in enumerate(words) if w and lens[i] > 1]
        if not miss or not src:
            break
        lens[src[0]] -= 1
        lens[miss[0]] += 1
    return None, lens


def run(cmd):
    p = subprocess.run(cmd, capture_output=True, text=True)
    return p.stdout, p.stderr, p.returncode


JOBS = {
    # name: (seg, left_files, right_files)
    "seg3_ship_2word_alpha": (3, [os.path.join(S, "seg34", "wasd_pinned.txt")],
                              [ALPHA, ALPHA]),
    "seg3_ship_3word_g10k":  (3, [os.path.join(S, "seg34", "wasd_pinned.txt")],
                              [G10K, G10K, G10K]),
    "seg3_ship_fixed":       (3, [os.path.join(S, "seg34", "wasd_pinned.txt")],
                              [os.path.join(S, "seg34", "ship_fixed.txt")]),
    "seg4_sky_3word_g10k":   (4, [os.path.join(S, "seg34", "scramble_dirs.txt")],
                              [G10K, G10K, G10K]),
}
# segment 2: every six-unit case-sensitive chess encoding at full 14^6, crossed
# with the exact-fit wonders space. The published sweeps arranged the fixed 12
# pieces (203.6M strings); 14^6 with repetition over all 14 board pieces, in
# seven unit encodings and three cases, is a different and larger space.
for enc in ("pf", "pr", "fp", "rp", "fr", "rf", "Fr"):
    for case in ("fen", "up", "lo"):
        fn = os.path.join(S, "seg2", "chess6", f"{enc}_{case}.txt")
        if os.path.exists(fn):
            JOBS[f"seg2_chess6_{enc}_{case}_wsmall"] = (
                2, [fn, fn, fn], [os.path.join(S, "seg2", "wonders_small.txt")])
# and the strongest single chess readings against the full wonders space
JOBS["seg2_chess4_wonders_full"] = (
    2, [os.path.join(S, "seg2", "chess4", "pfr_fen.txt")],
    [os.path.join(S, "seg2", "wonders_full.txt")])


def log(msg):
    print(msg, flush=True)
    with open(LOG, "a", encoding="utf-8") as f:
        f.write(msg + "\n")


def do_job(name):
    seg, lefts, rights = JOBS[name]
    lw, rw = SEG_WIDTH[seg]
    log(f"\n---- {name} (seg {seg}) {time.strftime('%FT%TZ', time.gmtime())} ----")
    # witness left: first word of width lw in the (first) left list
    witl = first_word(lefts[0], lw) if len(lefts) == 1 else None
    if len(lefts) > 1:
        # product left: even split
        witl, _ = pick_right_witness(lefts, lw)
    witr, _ = pick_right_witness(rights, rw)
    if not witl or not witr:
        log(f"  !! could not build a witness (left={witl}, right={witr}); SKIP")
        return
    args = [BIN, "--seg", str(seg)]
    for p in lefts:
        args += ["--left", p]
    for p in rights:
        args += ["--right", p]
    # witness run
    so, se, rc = run(args + ["--witness", witl, witr])
    ok = f"HIT {witl} | {witr}" in so
    log(f"  witness {witl}|{witr}: {'PASS' if ok else 'FAIL'}  ({se.strip().splitlines()[-1] if se.strip() else ''})")
    if not ok:
        log("  !! WITNESS FAILED — not running real sweep")
        log("     stdout: " + so.replace("\n", " ")[:300])
        return
    # real run
    errlog = os.path.join(S, "logs", f"{name}.real.err")
    with open(errlog, "w", encoding="utf-8") as ef:
        p = subprocess.Popen(args + ["--progress", "1"], stdout=subprocess.PIPE,
                             stderr=ef, text=True)
        out, _ = p.communicate()
    tested = hits = "?"
    hitlines = []
    for line in out.splitlines():
        if line.startswith("TESTED"):
            tested = line.split()[1]
        elif line.startswith("HITS"):
            hits = line.split()[1]
        elif line.startswith("HIT "):
            hitlines.append(line)
    tail = ""
    try:
        tail = open(errlog, encoding="utf-8").read().strip().splitlines()[-1]
    except Exception:
        pass
    log(f"  REAL: tested={tested} hits={hits}   {tail}")
    for h in hitlines:
        log("  " + h)
    if hits not in ("0", "?"):
        log("  *** NONZERO HITS — VERIFY WITH tools/oracle.py ***")


if __name__ == "__main__":
    which = sys.argv[1:] or list(JOBS)
    log(f"===== queue {time.strftime('%FT%TZ', time.gmtime())}: {which} =====")
    for name in which:
        if name not in JOBS:
            log(f"  unknown job {name}")
            continue
        do_job(name)
    log("===== queue done =====")
