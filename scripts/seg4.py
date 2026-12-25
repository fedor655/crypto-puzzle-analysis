import sys, os, itertools, hashlib
sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "tools"))
import oracle as O

def test_seg(seg, left, right):
    la, lb = O.SEGMENTS[seg][3]
    key = (O.normalise_answer(la, left) + O.normalise_answer(lb, right)).encode()
    if len(key) != 32:
        return None
    return O.segment_oracle(seg, key)

# ---------- SCRAMBLE (clue 2, 15 chars) transform candidates ----------
S = "s-bcBPEFfJDfeFmksmPOkChDhrgBqjD-i---ffeNB"   # 41 chars, 15 capitals
def val(c, base):   # base 0 -> a=0..z=25 ; base 1 -> a=1..z=26
    return (ord(c.lower()) - ord('a')) + base
def to_letter(v):   # map int -> lowercase letter a..z
    return chr(ord('a') + (v % 26))

def scramble_variants():
    out = {}
    chars = list(S)
    for base in (0, 1):
        for lowsign in (-1, +1):
            capsign = -lowsign if False else +1   # cap always + ; also try cap=lowsign later
            for capsign in (+1, -1):
                for emit in ('after', 'before'):
                    for dash in ('skip', 'reset', 'sub', 'add'):
                        for outbase in (0, 1):
                            acc = 0
                            res = []
                            for c in chars:
                                if c == '-':
                                    if dash == 'reset': acc = 0
                                    elif dash == 'sub': acc -= 0
                                    continue
                                if c.isupper():
                                    if emit == 'before':
                                        res.append(to_letter(acc - outbase))
                                        acc += capsign * val(c, base)
                                    else:
                                        acc += capsign * val(c, base)
                                        res.append(to_letter(acc - outbase))
                                else:
                                    acc += lowsign * val(c, base)
                            if len(res) == 15:
                                out[''.join(res)] = ('acc', base, lowsign, capsign, emit, dash, outbase)
    # framework B: per-capital independent = cap +/- sum(lowercase in a window)
    caps = [(i, c) for i, c in enumerate(chars) if c.isupper()]
    lows = [(i, c) for i, c in enumerate(chars) if c.islower()]
    for base in (0, 1):
        for window in ('before', 'after', 'between'):
            for sign in (-1, +1):
                for outbase in (0, 1):
                    res = []
                    capidx = [i for i, c in caps]
                    for k, (ci, cc) in enumerate(caps):
                        if window == 'before':
                            lo = capidx[k-1] if k > 0 else -1
                            seg = [c for i, c in lows if lo < i < ci]
                        elif window == 'after':
                            hi = capidx[k+1] if k+1 < len(caps) else len(chars)
                            seg = [c for i, c in lows if ci < i < hi]
                        else:
                            lo = capidx[k-1] if k > 0 else -1
                            hi = capidx[k+1] if k+1 < len(caps) else len(chars)
                            seg = [c for i, c in lows if lo < i < hi and i != ci]
                        s = sum(val(c, base) for c in seg)
                        v = val(cc, base) + sign * s
                        res.append(to_letter(v - outbase))
                    if len(res) == 15:
                        out[''.join(res)] = ('B', base, window, sign, outbase)
    return out

# ---------- SKY (clue 8, 17 chars) candidates ----------
TRACKS = ["fewandfarbetween","thesuffocatingcarrier","thesurrogate","exitlight",
          "ghostmarch","nocturnalsugars","allartmustdie","daylightbrings",
          "hillsoflife","asseenfromafar","thegreatadventure","sequels","secondsofdream"]
CELLS = "ehk-bqNEFRUn-"   # 13 cells
def sky_variants():
    out = set()
    letters = [c for c in CELLS if c != '-']   # e h k b q N E F R U n
    # (a) alphabet positions concatenated
    alpha = ''.join(str(ord(c.lower())-96) for c in letters)
    out.add(alpha)                         # 58112171456182114
    out.add(alpha[::-1])
    # (c) track-position reading: for each non-dash cell i (track i), position of that letter in track
    #     using first and last occurrence, 1-indexed
    def track_pos(occ):
        s = ''
        ti = 0
        for ci, c in enumerate(CELLS):
            if c == '-':
                ti += 1; continue
            t = TRACKS[ti] if ti < len(TRACKS) else ''
            lc = c.lower()
            positions = [j+1 for j, ch in enumerate(t) if ch == lc]
            if not positions:
                return None
            p = positions[0] if occ == 'first' else positions[-1]
            s += str(p); ti += 1
        return s
    for occ in ('first','last'):
        tp = track_pos(occ)
        if tp: out.add(tp)
    # keep only length-17 ones (filter later by oracle length check)
    return out

def main():
    assert O.selftest(verbose=False)
    scr = scramble_variants()
    sky = sky_variants()
    print(f"scramble variants: {len(scr)}   sky variants: {len(sky)}")
    for s in list(sky)[:10]:
        print("  sky:", s, "len", len(s))
    tested = 0
    for skv in sky:
        if len(skv) != 17:
            continue
        for sc in scr:
            tested += 1
            r = test_seg(4, sc, skv)
            if r is not None:
                print("!!!! SEG4 MATCH", "scramble=", sc, "sky=", skv, "->", r.hex(), scr[sc])
    print("seg4 tested pairs:", tested, " (0 matches unless printed above)")

if __name__ == "__main__":
    main()
