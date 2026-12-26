import sys, itertools, time
from oracle import check_key
from run_imagine_dates import forms, MON

def roman(n):
    vals = [(1000,"m"),(900,"cm"),(500,"d"),(400,"cd"),(100,"c"),(90,"xc"),(50,"l"),(40,"xl"),(10,"x"),(9,"ix"),(5,"v"),(4,"iv"),(1,"i")]
    out = ""
    for v, s in vals:
        while n >= v: out += s; n -= v
    return out

def extra_forms(y, m, d):
    """forms not covered by the first run: roman numerals, ordinals, zero-padded digits"""
    out = set()
    Y, M, D = f"{y:04d}", f"{m:02d}", f"{d:02d}"
    ry, rm, rd = roman(y), roman(m), roman(d)
    for a, b, c in itertools.permutations([ry, rm, rd]): out.add(a+b+c)
    out.add((ry+rm+rd)*2); out.add((ry+rd+rm)*2); out.add(ry*2); out.add(ry+rm+rd+Y+M+D); out.add(Y+M+D+ry+rm+rd)
    out.add(Y+D+M+ry+rd+rm); out.add(ry+rd+rm+Y+D+M)
    for L in (Y+M+D, Y+D+M, M+D+Y, D+M+Y):
        out.add("".join("0"+c for c in L))          # each digit as two digits
    suf = "th" if 11 <= d <= 13 else {1:"st",2:"nd",3:"rd"}.get(d % 10, "th")
    full = ["january","february","march","april","may","june","july","august","september","october","november","december"][m-1]
    mon = MON[m-1]
    for t in (f"{full}{d}{suf},{Y}", f"{full}{d}{suf}{Y}", f"{d}{suf}{full}{Y}", f"{d}{suf}of{full}{Y}", f"{d}{suf}of{full}", f"{full}{d}{suf}",
              f"{mon}{d}{suf},{Y}", f"{mon}{d}{suf}{Y}", f"{mon}.{d}{suf},{Y}", f"{full}{d},{Y}", f"the{d}{suf}of{full}", f"{full}the{d}{suf}",
              f"{full}{d}{suf}{Y[-2:]}", f"{d}{suf}{full}{Y[-2:]}"):
        if len(t) == 16: out.add(t)
        if len(t) == 8: out.add(t*2)
    return out

BASES = {"pearl": (1941,12,7), "literal": (1941,7,12), "pearl_jp": (1941,12,8), "lennon_death": (1980,12,8), "lennon_uk": (1980,12,9),
         "lennon_birth": (1940,10,9), "imagine_us": (1971,9,9), "imagine_uk": (1971,10,8), "imagine_single": (1971,10,11), "jfk": (1963,11,22)}
BEACH0 = "536531#276755365"

def run(label, beach_list, cand_iter):
    n = 0; t0 = time.time()
    bl = [b.encode("latin-1") for b in beach_list]
    for tag, s in cand_iter:
        s = s.replace(" ", "").lower()
        if len(s) != 16: continue
        sb = s.encode("latin-1")
        for b in bl:
            n += 1
            if check_key(1, sb + b): print("HIT", label, tag, s, "beach=", b.decode()); sys.stdout.flush()
    print(f"{label}: {n} keys tested in {time.time()-t0:.0f}s"); sys.stdout.flush()

mode = sys.argv[1]
if mode == "extra":
    # new 16-char renderings across the year range, confirmed-beach only
    def gen():
        for name, (y, m, d) in BASES.items():
            for nn in range(-2100, 5001):
                yy = y + nn
                if yy < 1: continue
                for s in extra_forms(yy, m, d): yield (f"{name}+{nn}", s)
    run("extra-forms", [BEACH0], gen())
elif mode == "beachvar":
    # simplest imagine readings x every single-character variant of the 15-degree melody string
    core = "536531276755365"
    chars = "#b+-'.*^_/\\|~!?,;:sfhqxn0123456789"
    variants = {BEACH0}
    for i in range(16):
        for c in chars: variants.add(core[:i] + c + core[i:])
    # also: bend written as a flat second, or as a different degree
    for x in ("2b","b2","#1","1+","+1","1-","2-","15","05"): variants.add("53653"+x+"276755365")
    variants = sorted(variants)
    dates = [(1941,12,7),(1941,7,12),(1941,12,8),(1980,12,8),(1980,12,9),(1945,12,7),(1945,7,12),(1984,12,8),(1981,12,7),(1981,7,12),(2020,12,8),(1950,12,7),(1949,12,8),(1940,10,9)]
    cands = []
    for (y,m,d) in dates:
        for s in set(forms(y,m,d)) | extra_forms(y,m,d): cands.append((f"{y}-{m}-{d}", s))
    for s in "willliveininfamy rememberdecember markdavidchapman strawberryfields december7th,1941 fortodayfortoday infamousinfamous nineteenfortyone imaginethepeople livinglifeinpeace adaythatwilllive saturdaysaturday decemberdecember".split():
        cands.append(("phrase", s))
    print("beach variants:", len(variants), "imagine candidates:", len(cands))
    run("beach-variants", variants, cands)
