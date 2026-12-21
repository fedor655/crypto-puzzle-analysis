"""Clue 2 is not an answer. It is an instruction, and it decodes exactly.

The eight anagrams above the long string read

    ot rleow utbrctsa aacpilt hwti dioiatdn het ryuo
    -> "With addition to your capital, subtract the lower"

and with the spaces removed that sentence is 41 letters, exactly the length of
the mixed-case string drawn under it. So the sentence is not just a rule, it is
the base text, and the string is the shift applied to it, one character per
letter, added where the shift character is a capital and subtracted where it is
lowercase, with a dash meaning zero:

    base   withadditiontoyourcapitalsubtractthelower
    shift  s-bcBPEFfJDfeFmksmPOkChDhrgBqjD-i---ffeNB
    plain  directionsshouldbespelledandcheckthefirst

"Directions should be spelled, and check the first."

Credit: this decode was posted by @IvanWest33 in floflo777/open-crypto-puzzles
issue #53 on 2026-12-06. It is not recorded in that repository's own notes for
the puzzle. It is re-derived from scratch here, character by character.

What it is worth. Clue 3 is the direction clue, and its grid cell is a number
plus an arrow. Spelled out, the three cells the sand names come out at exactly
the lengths of the three sand strings:

    (1,4) = 6 right -> "sixright"   8 characters,  sand string G0dcbA-A   8
    (3,0) = 8 down  -> "eightdown"  9 characters,  sand string BDfgFK-FC  9
    (5,6) = 5 left  -> "fiveleft"   8 characters,  which is the length `wasd`
                                                   needs, and 5,6 is the
                                                   question the sand asks

So the reading this instruction points at for clue 3 is `fiveleft`.
"""
import string

BASE = "withadditiontoyourcapitalsubtractthelower"
SHIFT = "s-bcBPEFfJDfeFmksmPOkChDhrgBqjD-i---ffeNB"
EXPECTED = "directionsshouldbespelledandcheckthefirst"

ANAGRAMS = ["ot", "rleow", "utbrctsa", "aacpilt", "hwti", "dioiatdn", "het", "ryuo"]
SENTENCE = ["to", "lower", "subtract", "capital", "with", "addition", "the", "your"]

NUM = ["zero", "one", "two", "three", "four", "five", "six", "seven", "eight", "nine"]
DIRWORD = {"U": "up", "D": "down", "L": "left", "R": "right"}


def value(ch):
    return 0 if ch == "-" else ord(ch.lower()) - ord("a") + 1


def decode(base=BASE, shift=SHIFT):
    out = []
    for b, s in zip(base, shift):
        d = value(b) + (value(s) if s.isupper() else -value(s))
        out.append(chr((d - 1) % 26 + ord("a")))
    return "".join(out)


def spelled(cell):
    """A grid cell like '6R' written out: 6 right -> sixright."""
    return NUM[int(cell[0])] + DIRWORD[cell[1]]


if __name__ == "__main__":
    for a, w in zip(ANAGRAMS, SENTENCE):
        assert sorted(a) == sorted(w), (a, w)
    print("all eight anagrams check out against the sentence")
    print(f"  base  {BASE}  ({len(BASE)})")
    print(f"  shift {SHIFT}  ({len(SHIFT)})")
    got = decode()
    print(f"  plain {got}  ({len(got)})")
    print(f"  equals the published decode: {got == EXPECTED}")

    print("\nthe instruction applied to clue 3, with the grid cells the sand names:")
    for coord, cell, sand in ((("1,4"), "6R", "G0dcbA-A"),
                              (("3,0"), "8D", "BDfgFK-FC"),
                              (("5,6"), "5L", None)):
        w = spelled(cell)
        if sand is None:
            print(f"  ({coord}) = {cell} -> {w!r} ({len(w)})   <- the question; "
                  f"wasd needs 8")
        else:
            print(f"  ({coord}) = {cell} -> {w!r} ({len(w)})   sand string "
                  f"{sand!r} ({len(sand)})   lengths agree: {len(w) == len(sand)}")
