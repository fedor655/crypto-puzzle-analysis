"""Segment 4 (scramble 15 + sky 17, IV seconds_of_dream): accumulator readings.

The clue 2 anagrams say, in plain words, "With your capital, addition. To the
lower, subtract." The 41-cell working string, re-read from clue2_scramble.jpg
in this session and matching the published reading character for character, is

    s-bcBPEFfJDfeFmksmPOkChDhrgBqjD-i---ffeNB

41 cells, 15 capitals, and the answer is 15 characters -- one output per
capital. This sweeps the readings that follow from that: carry an accumulator
across the string, add on a capital and subtract on a lowercase letter, and
emit a character at each capital. Crossed with the sky candidates.

Result as of 2026-12-21: 0 matches. Recorded as a negative.
"""
import os
import string
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import ptgkit  # noqa: E402

SCRAMBLE = "s-bcBPEFfJDfeFmksmPOkChDhrgBqjD-i---ffeNB"
assert len(SCRAMBLE) == 41 and sum(c.isupper() for c in SCRAMBLE) == 15

SKY = [
    "58112171456182114",            # alphabet positions of the 11 letters of clue 8
    "58112171456182114"[::-1],
    "enterthenightmare",            # 17 letters, the ENTER reading of lead 4
    "exitlightenternig",
    "enternightexitday",
    "offtoneverneverla",
    "sleepwithoneeyeop",
]

ALPHA = string.ascii_lowercase
OUTS = {26: ALPHA, 10: "0123456789", 36: "0123456789" + ALPHA}


def accumulator_readings():
    for base in (0, 1):
        for dash in ("zero", "reset"):
            for sign in (1, -1):
                for mod, out in OUTS.items():
                    for rev in (False, True):
                        for off in range(mod):
                            s = SCRAMBLE[::-1] if rev else SCRAMBLE
                            acc, res = 0, []
                            for ch in s:
                                if ch == "-":
                                    if dash == "reset":
                                        acc = 0
                                    continue
                                v = ord(ch.lower()) - ord("a") + base
                                acc += (sign * v) if ch.isupper() else (-sign * v)
                                if ch.isupper():
                                    res.append(out[(acc + off) % mod])
                            if len(res) == 15:
                                yield "".join(res)


def local_readings():
    """Each capital minus the run of lowercase letters next to it."""
    for base in (0, 1):
        for where in ("before", "after"):
            for mod, out in OUTS.items():
                for off in range(mod):
                    seq = SCRAMBLE if where == "before" else SCRAMBLE[::-1]
                    res, run = [], 0
                    for ch in seq:
                        if ch == "-":
                            continue
                        v = ord(ch.lower()) - ord("a") + base
                        if ch.isupper():
                            res.append(out[(v - run + off) % mod])
                            run = 0
                        else:
                            run += v
                    if where == "after":
                        res = res[::-1]
                    if len(res) == 15:
                        yield "".join(res)


if __name__ == "__main__":
    if not ptgkit.selftest():
        sys.exit("oracle selftest failed")
    cands = sorted({r for r in accumulator_readings()} | {r for r in local_readings()})
    rep = {}
    hits = ptgkit.sweep(4, cands, SKY, rep)
    print(f"distinct scramble readings: {len(cands)}")
    print(f"sky candidates: {len(SKY)}")
    print(f"pairs tested: {rep['tested']}  matches: {len(hits)}")
    for h in hits:
        print("*** MATCH", h)
    print("examples of the readings produced:", cands[:4])
