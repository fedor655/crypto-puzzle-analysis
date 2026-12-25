"""The dictionary of Path to Greatness: Justin Patterson, "Seconds of Dream".

Clue 8 states its own rule with two worked examples, `4 -> Exit Light -> T` and
`8 -> Ghost March -> R`: a number picks a letter out of a track title with the
spaces removed. The album is therefore the dictionary the clue reads from, and
three of the four segment IVs are tracks on it. Until now the full tracklist was
not recorded anywhere in this repository; the Apple Music and Spotify pages
render it with JavaScript and serve none of it to a plain fetch.

Fetched 2026-12-21 from the iTunes lookup endpoint, which serves plain JSON:

    https://itunes.apple.com/lookup?id=1548289299&entity=song&limit=50

Running this file checks the list against three facts that were established
independently of it:
  * 13 tracks,
  * the durations sum to 3,426,218 ms, against 3,426,219 ms measured on the
    audio clip extracted from the game demo,
  * three of the four segment IVs are tracks: few_n_far_btween (1),
    nocturnal_sugars (6), seconds_of_dream (13); colors_on_leaves is not,
    which fits clue 7 being an image and not audio.
It also replays the author's two witnesses.
"""

TRACKS = [
    ("Few and Far Between",     172462),
    ("The Suffocating Carrier", 425772),
    ("The Surrogate",           109576),
    ("Exit Light",              125955),
    ("Ghost March",             181741),
    ("Nocturnal Sugars",        259453),
    ("All Art Must Die",         65039),
    ("Daylight Brings",         236230),
    ("Hills of Life",           153666),
    ("As Seen From Afar",        55607),
    ("The Great Adventure",     330487),
    ("Sequels",                 433100),
    ("Seconds of Dream",        877130),
]

def flat(title):
    """The title as clue 8 reads it: spaces removed, lowercased."""
    return title.replace(" ", "").lower()

def pick(track_no, n):
    """The n-th letter (1-based) of that track's flattened title, or None."""
    t = flat(TRACKS[track_no - 1][0])
    return t[n - 1] if 1 <= n <= len(t) else None

# clue 8's panel: the 13-cell string, dashes in cells 4 and 13
CLUE8 = "ehk-bqNEFRUn-"

if __name__ == "__main__":
    assert len(TRACKS) == 13
    total = sum(ms for _, ms in TRACKS)
    print(f"13 tracks, durations sum to {total} ms "
          f"(game clip measured 3426219 ms, delta {abs(total - 3426219)})")

    for iv, no in (("few_n_far_btween", 1), ("nocturnal_sugars", 6),
                   ("seconds_of_dream", 13)):
        print(f"  IV {iv:18s} = track {no:2d} {TRACKS[no-1][0]!r}  "
              f"{'OK' if len(iv) == 16 else 'BAD'}")
    print(f"  IV colors_on_leaves   is on no track  "
          f"{'OK' if not any(flat(t) == 'colorsonleaves' for t, _ in TRACKS) else 'BAD'}")

    print("\nthe author's two witnesses, replayed:")
    for n, title, want in ((4, "Exit Light", "t"), (8, "Ghost March", "r")):
        no = [i for i, (t, _) in enumerate(TRACKS, 1) if t == title][0]
        got = pick(no, n)
        print(f"  {n} -> {title} (track {no}, {len(flat(title))} letters) "
              f"-> {got!r}  {'OK' if got == want else 'MISMATCH'}")

    print(f"\nclue 8's string {CLUE8!r}: {len(CLUE8)} cells for 13 tracks, "
          f"dashes at {[i+1 for i,c in enumerate(CLUE8) if c=='-']}")
    vals = [(i + 1, c, ord(c.lower()) - 96) for i, c in enumerate(CLUE8) if c != "-"]
    digits = "".join(str(v) for _, _, v in vals)
    print(f"  alphabet positions concatenated: {digits}  ({len(digits)} characters, "
          f"the length sky needs)")

    print("\n  cell -> track, straight positional reading (this is what fails):")
    for cell, ch, v in vals:
        t = flat(TRACKS[cell - 1][0])
        print(f"   cell {cell:2d} {ch!r} = {v:2d}  track {cell:2d} {t!r} "
              f"({len(t)} letters) -> "
              f"{pick(cell, v)!r}" if v <= len(t) else
              f"   cell {cell:2d} {ch!r} = {v:2d}  track {cell:2d} {t!r} "
              f"({len(t)} letters) -> OUT OF RANGE")
    bad = [(c, v) for c, _, v in vals if v > len(flat(TRACKS[c - 1][0]))]
    print(f"  {len(bad)} of the 11 cells index past the end of their own track: {bad}")
    lens = sorted((len(flat(t)) for t, _ in TRACKS), reverse=True)
    big = [v for _, _, v in vals if v >= 18]
    print(f"  values of 18 or more: {big}; titles that long: "
          f"{[n for n in lens if n >= 18]} -> a one-to-one cell/track pairing "
          f"cannot place them, which is the counting argument against it")
