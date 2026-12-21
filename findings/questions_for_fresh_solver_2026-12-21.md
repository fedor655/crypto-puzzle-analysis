# "Path to Greatness" LTC puzzle — briefing + open questions for a fresh solver

You are helping crack an unsolved Litecoin treasure hunt by Justin Patterson (2021).
Everything you need to verify an idea is below. Please propose **specific, testable
readings**, not generic advice — and avoid anything already listed as ruled out.

## 1. The mechanism (how any guess is verified)

A 32-byte AES `super_key` is split into four INDEPENDENT 8-byte segments; each segment
is one AES-256-CBC block. Each segment's 32-byte AES key is **two clue answers
concatenated**. A segment is SOLVED when decrypting its single ciphertext block gives
plaintext whose **last 8 bytes are PKCS#7 padding `08 08 08 08 08 08 08 08`**
(false-positive 2⁻⁶⁴). So every segment is checkable alone, instantly.

Answer normalization (given by the author): remove spaces; lowercase every answer
**except clue 4 (chess), which keeps its case**.

| seg | ciphertext (base64) | IV (ASCII, 16 B) | key = answerA ++ answerB | lengths |
|---|---|---|---|---|
| 1 | `I2c6TXU/Z1oCKnEQTWZUvg==` | `few_n_far_btween` | imagine ++ beach | 16 + 16 |
| 2 | `RWaBo4ChEOM/i+MLy2NUpg==` | `nocturnal_sugars` | chess ++ wonders | 12 + 20 |
| 3 | `16GmtUINaYuN7f1RlBO5sQ==` | `colors_on_leaves` | wasd ++ ship | 8 + 24 |
| 4 | `7CZlZjwCMGUb/TZm07b9dg==` | `seconds_of_dream` | scramble ++ sky | 15 + 17 |

Check: `key32 = normalize(answerA) + normalize(answerB)`;
`P = AES256_CBC_decrypt(key32, IV, ciphertext)`; correct iff `P[8:16] == b"\x08"*8`.

Album "Seconds of Dream" track list (several clues map a number to a track, then take its
Nth letter): 1 `fewandfarbetween`, 2 `thesuffocatingcarrier`, 3 `thesurrogate`,
4 `exitlight`, 5 `ghostmarch`, 6 `nocturnalsugars`, 7 `allartmustdie`, 8 `daylightbrings`,
9 `hillsoflife`, 10 `asseenfromafar`, 11 `thegreatadventure`, 12 `sequels`,
13 `secondsofdream`.

## 2. PRIMARY TARGET — segment 1, because one half is already solved

**`beach` (16 chars) is CONFIRMED** = `536531#276755365`. It is the first 15 notes of the
album's title melody read as scale degrees in **D# minor** (first note A# = *sol*, matching
the beach poem's "pattern starts with the sun"; "counting starts with a deer" = do = 1).
Degrees `5 3 6 5 3 1 2 7 6 7 5 5 3 6 5`, with the 6th note a quarter-tone bend written as the
2-char `1#`. This was independently reproduced from the raw audio, so the melody/pitches are
not in doubt.

So **segment 1 reduces to finding `imagine` (16 chars).** The imagine clue is a poem plus one
printed number. Verbatim:

> Imagine all the people / Livin' life today
> Imagine life was taken / Left a number in its place
> Imagine that number of years / Past that fateful day
> Imagine it written twice / The infamous way
>
> **19410712**

The first two lines rewrite John Lennon's "Imagine" ("living life in peace" → "Livin' life
today"). "The infamous way" strongly evokes Pearl Harbor ("a date which will live in
infamy", 7 Dec 1941). Note `19410712` as YYYY-MM-DD is 12 July 1941 (not infamous); read with
day/month swapped it points at December 1941.

### Already RULED OUT for `imagine` (each tested against the confirmed beach, oracle-certified, 0 matches — do NOT re-propose):
- Every digit layout of 12 Jul 1941 AND of 7/8 Dec 1941 (YYYYMMDD, YYYYDDMM, MMDDYYYY,
  DDMMYYYY), written twice or as two different formats.
- December re-readings of the given digits (days 7/8/11/12 Dec 1941), all four formats, all
  ordered pairs.
- The literal block `19410712` followed by, preceded by, or split around (`1941`…`0712`) **any**
  8 free digits — 3×10¹⁰ keys brute-forced against the real ciphertext, 0.
- Word/phrase strings of length 16: `infamousinfamous`, `adaythatwilllive`,
  `nineteenfortyone`, `imaginethepeople`, `livinglifeinpeace`, etc.
- Calendar words doubled: 12 Jul 1941 = Saturday → `saturdaysaturday`; `decemberdecember`;
  month/day-of-week variants.

### The question for `imagine`
The poem reads like a PROCEDURE, not a literal date: "life was taken / **Left a number in its
place** / Imagine **that number of years / Past that fateful day** / Imagine **it written
twice** / The infamous way", with `19410712` given.
**What exact 16-character string is intended?** In particular:
- Is `19410712` the "number left in its place", and is "that number of years past that fateful
  day" a COMPUTATION (some day ± some number of years → a derived date) whose result is then
  written twice? If so, what are "that fateful day" and "that number of years"?
- Or is the final string a specific non-obvious rendering of a December-1941 date ("the
  infamous way")?
Give a concrete 16-char candidate (digits and/or letters, lowercase, no spaces) so it can be
run through the oracle.

## 3. The other three segments (each blocked on a READING rule, brute force already exhausted)

**Segment 2 = chess(12) ++ wonders(20).**
- chess poem: "A period of madness / From a symbol that's flown / Order in the court / From the
  front lines to the throne." Board (FEN) `4r3/rkp2p2/1p1p1np1/6N1/3B4/1QP5/2K5/8` — 14 pieces,
  black king b7, white king c2. Keeps its case. "A symbol that's flown" = a flag.
- wonders: 3 rows, each `[icon] [pennant] [icon] [pennant]` + a vinculum Roman numeral
  (**12772 / 5210 / 12061**, drawn in red). Icons look like rebuses for album tracks
  (a ghost = "Ghost March"; an ox/bull = carrier = "The Suffocating Carrier"; others: anchor,
  two horned demons, a cross/mast on waves, star-?-star). Pennants vary by direction (↑↓←→) and
  fill. Poem: "Charting the eight wonders / A thousand maps drawn with blood / A bit of help from
  each line / … / With the stars in the sky our guide."
- Open: the rule turning the 14 chess pieces into 12 chars, and the icons+pennants+numerals
  into 20 chars. (A full 861M-pair brute of simple chess×wonders encodings = 0.)

**Segment 3 = wasd(8) ++ ship(24).**
- wasd: a 10×10 grid of (number, direction∈{up,down,left,right}) pairs, with 4 cells holding a
  numbered star instead of an arrow. Strongly reads as the spelled direction of the sand-marked
  cell → `fiveleft` (8 chars) is the motivated answer.
- ship: Ship.png hides a **picture** in the red-channel LSB (a dithered scene — two faces and a
  central ship/rigging), confirmed "a picture, not text". Poem: "A red sky at night / Not the
  least bit significant / A channel for light / And a ship so magnificent // The cold, dark
  night / Moves towards its maker / The vast, frigid ocean / The great undertaker" (Titanic /
  iceberg theme).
- Open: what 24-char string the ship picture encodes. (Reading deck-plan TEXT is a confirmed
  dead end.)

**Segment 4 = scramble(15) ++ sky(17).**
- scramble: 8 anagrams that decode to "With your capital, addition. To the lower, subtract.",
  above a 41-cell mixed-case string `s-bcBPEFfJDfeFmksmPOkChDhrgBqjD-i---ffeNB` (dashes at cells
  2,32,34,35,36; 15 capitals). Capitals add / lowercase subtract — some index arithmetic.
- sky: rule "number → album track → Nth letter of the track", worked examples
  `4 → Exit Light → T` (exitlight[4]=t) and `8 → Ghost March → R` (ghostmarch[8]=r); a row of 13
  `?` resolves to the partial `ehk-bqNEFRUn-`; the panel's icons are the same track-rebuses as
  wonders.
- Open: the per-position pairing (which number and which track fill each of the 17 positions)
  to complete `ehk-bqNEFRUn-`.

## 4. The questions, condensed
1. **imagine (highest value — the other half is solved):** give a concrete 16-char string the
   poem + `19410712` produces, per the procedure reading above. Is it a computed date
   (fateful-day ± years), and if so what are the day and the number?
2. **sky:** map each wonders/sky icon to its album track and identify the letter-index number, to
   complete `ehk-bqNEFRUn-` (17 chars).
3. **wonders/chess:** what rule turns the pennants + Roman numerals (12772/5210/12061) + icons
   into 20 chars, and the chess position into 12 chars?
4. **ship:** what 24-char string does the hidden Ship.png picture encode (title / name / caption),
   given it is "a picture, not text"?

Any concrete candidate can be verified in seconds with the oracle above. Prize escrow
`LUtL7qnm3gzxKjHcfVLSjydqhhinTVmTmS` is still unspent.
