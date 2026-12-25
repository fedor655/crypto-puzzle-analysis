"""Wide run: the full derived-date family (run_imagine_dates.forms) for every base date and
year offset, tested against ALTERNATIVE spellings of the beach melody string.
The confirmed spelling 536531#276755365 is a hypothesis (the 6th note is a quarter-tone bend
written as the 2-char '1#'); nothing about beach is oracle-certified until segment 1 opens."""
import sys, time
from oracle import check_key
from run_imagine_dates import forms, BASES

core_head, core_tail = "53653", "276755365"          # degrees 1-5 and 7-15
BENDS = ["2b","b2","#1","1+","+1","1-","-1","2-","-2","1^","1'","1*","1.","1/","1~","11","12","15","05","1_","1,","1b","b1","1s","1h"]
beaches = [(core_head + x + core_tail).encode() for x in BENDS]
nmin, nmax = int(sys.argv[1]), int(sys.argv[2])
n = 0; t0 = time.time()
for name, (y, m, d) in BASES.items():
    for off in range(nmin, nmax + 1):
        yy = y + off
        if not (0 <= yy <= 9999): continue
        for s in set(forms(yy, m, d)):
            sb = s.encode()
            for b in beaches:
                n += 1
                if check_key(1, sb + b):
                    print("HIT", name, off, s, "beach=", b.decode(), flush=True)
    print(f"done base {name}: {n} keys, {time.time()-t0:.0f}s", flush=True)
print("TOTAL", n, "keys;", len(beaches), "beach variants; no further hits" , flush=True)
