import sys, datetime, itertools
from oracle import check_key

BEACH = b"536531#276755365"
def test(s, tag):
    s = s.replace(" ", "").lower()
    if len(s) != 16: return
    if check_key(1, s.encode("latin-1") + BEACH):
        print("HIT", tag, s); sys.stdout.flush()

MON = ["jan","feb","mar","apr","may","jun","jul","aug","sep","oct","nov","dec"]
def forms(y, m, d):
    Y, M, D = f"{y:04d}", f"{m:02d}", f"{d:02d}"
    yy = Y[-2:]
    digit = [Y+M+D, Y+D+M, M+D+Y, D+M+Y]
    out = []
    # doubled and all ordered pairs of the four digit layouts
    for a, b in itertools.product(digit, repeat=2): out.append(a+b)
    # each digit written twice
    for a in digit: out.append("".join(c*2 for c in a))
    # a layout followed by its reverse
    for a in digit: out.append(a + a[::-1])
    # two-digit-year punctuated forms (8 chars), doubled
    for sep in "/-.":
        for a in (M+sep+D+sep+yy, D+sep+M+sep+yy, yy+sep+M+sep+D, yy+sep+D+sep+M):
            out.append(a+a)
    # textual month forms (8 chars only), doubled, and paired with digit layouts
    mon = MON[m-1]
    txt = [t for t in (f"{mon}{d}{Y}", f"{d}{mon}{Y}", f"{Y}{mon}{d}", f"{mon}{D}{yy}{yy[-1]}") if len(t) == 8]
    txt = [t for t in txt if t.isalnum()]
    for t in txt:
        out.append(t+t)
        for a in digit: out.append(t+a); out.append(a+t)
    return out

BASES = {
    "pearl": (1941,12,7), "literal": (1941,7,12), "pearl_jp": (1941,12,8),
    "lennon_death": (1980,12,8), "lennon_birth": (1940,10,9),
    "imagine_us": (1971,9,9), "imagine_uk": (1971,10,8), "imagine_single": (1971,10,11),
    "jfk": (1963,11,22), "sept11": (2001,9,11),
}
if __name__ == "__main__":
    NMAX = int(sys.argv[1]) if len(sys.argv) > 1 else 5000
    n_tested = 0
    for name, (y, m, d) in BASES.items():
        for n in range(-100, NMAX+1):
            yy = y + n
            if not (0 <= yy <= 9999): continue
            for s in forms(yy, m, d):
                n_tested += 1
                test(s, f"{name}+{n}")
    print("date candidates tested:", n_tested)
