"""For each letter of the sky partial ehk-bqNEFRUn-, list every (track, 1-based index) that
can produce it under the clue's rule 'number -> album track -> Nth letter'."""
TRACKS = ["fewandfarbetween","thesuffocatingcarrier","thesurrogate","exitlight","ghostmarch","nocturnalsugars",
          "allartmustdie","daylightbrings","hillsoflife","asseenfromafar","thegreatadventure","sequels","secondsofdream"]
alphabet = sorted(set("".join(TRACKS)))
print("letters that occur in NO track:", "".join(c for c in "abcdefghijklmnopqrstuvwxyz" if c not in alphabet))
# sanity on the worked examples
assert TRACKS[3][4-1] == "t" and TRACKS[4][8-1] == "r"
partial = "ehk-bqNEFRUn-"
for pos, ch in enumerate(partial, 1):
    if ch == "-": print(f"pos {pos:2d}: ?"); continue
    c = ch.lower()
    opts = [(t+1, i+1) for t, name in enumerate(TRACKS) for i, l in enumerate(name) if l == c]
    print(f"pos {pos:2d} '{ch}': {len(opts):2d} options -> " + ", ".join(f"T{t}[{i}]" for t, i in opts))
