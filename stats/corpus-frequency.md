# Old English — letter & word frequency analysis

_Generated 2026-12-04 from the corpora in `corpus/` (see `sources.md`). Case-folded; punctuation/whitespace/digits excluded from letter counts (totals in §6)._

## Corpus overview

| source | genre | raw size | letters | tokens |
|---|---|---:|---:|---:|
| echoe | prose — anonymous & Wulfstanian homilies, hagiography | 3,550,232 B | 2,437,665 | 549,572 |
| beowulf | poetry — Beowulf + Finnsburh Fragment | 959,395 B | 87,895 | 19,312 |
| pacoroe | prose — Orosius, St Mark, ChronA, Ælfric, laws | 2,222,808 B | 114,518 | 25,270 |
| **pooled** | | | **2,640,078** | **594,154** |

## 1. Normalized-alphabet frequency (macrons folded into plain vowels) — **key-load table**

Macron vowels (ā ē ī ō ū ȳ ǣ), ċ/ġ, đ, ę folded onto their base letter; ᵹ→g, ƿ→w.

| rank | letter | count | % of letters |
|---:|---|---:|---:|
| 1 | e | 368,798 | 13.969% |
| 2 | n | 256,994 | 9.734% |
| 3 | a | 233,572 | 8.847% |
| 4 | o | 155,120 | 5.876% |
| 5 | s | 145,604 | 5.515% |
| 6 | d | 142,678 | 5.404% |
| 7 | i | 136,505 | 5.170% |
| 8 | r | 127,819 | 4.841% |
| 9 | t | 104,482 | 3.958% |
| 10 | l | 103,444 | 3.918% |
| 11 | h | 96,887 | 3.670% |
| 12 | m | 91,314 | 3.459% |
| 13 | g | 89,797 | 3.401% |
| 14 | þ | 85,428 | 3.236% |
| 15 | æ | 79,654 | 3.017% |
| 16 | w | 74,328 | 2.815% |
| 17 | u | 72,556 | 2.748% |
| 18 | c | 68,930 | 2.611% |
| 19 | f | 62,002 | 2.348% |
| 20 | ð | 55,449 | 2.100% |
| 21 | y | 40,463 | 1.533% |
| 22 | b | 34,525 | 1.308% |
| 23 | p | 10,457 | 0.396% |
| 24 | x | 1,979 | 0.075% |
| 25 | q | 691 | 0.026% |
| 26 | k | 245 | 0.009% |
| 27 | z | 176 | 0.007% |
| 28 | v | 136 | 0.005% |
| 29 | đ | 43 | 0.002% |
| 30 | j | 2 | 0.000% |

## 2. Raw letter frequency — length marks kept distinct

Includes every character classified as a letter; explicit zero rows for the letters requested but not present in these normalized editions
(ċ, ġ dotted forms; ƿ wynn; ᵹ insular g; ⁊ Tironian *and*; ŷ — this corpus prints long y as ȳ).

| rank | letter | count | % of letters |
|---:|---|---:|---:|
| 1 | e | 366,469 | 13.881% |
| 2 | n | 256,994 | 9.734% |
| 3 | a | 232,078 | 8.791% |
| 4 | o | 154,164 | 5.839% |
| 5 | s | 145,604 | 5.515% |
| 6 | d | 142,678 | 5.404% |
| 7 | i | 135,499 | 5.132% |
| 8 | r | 127,819 | 4.841% |
| 9 | t | 104,482 | 3.958% |
| 10 | l | 103,444 | 3.918% |
| 11 | h | 96,887 | 3.670% |
| 12 | m | 91,314 | 3.459% |
| 13 | g | 89,797 | 3.401% |
| 14 | þ | 85,428 | 3.236% |
| 15 | æ | 78,573 | 2.976% |
| 16 | w | 74,328 | 2.815% |
| 17 | u | 72,129 | 2.732% |
| 18 | c | 68,930 | 2.611% |
| 19 | f | 62,002 | 2.348% |
| 20 | ð | 55,449 | 2.100% |
| 21 | y | 40,187 | 1.522% |
| 22 | b | 34,525 | 1.308% |
| 23 | p | 10,457 | 0.396% |
| 24 | ē | 2,328 | 0.088% |
| 25 | x | 1,979 | 0.075% |
| 26 | ā | 1,494 | 0.057% |
| 27 | ǣ | 1,081 | 0.041% |
| 28 | ī | 1,006 | 0.038% |
| 29 | ō | 956 | 0.036% |
| 30 | q | 691 | 0.026% |
| 31 | ū | 427 | 0.016% |
| 32 | ȳ | 276 | 0.010% |
| 33 | k | 245 | 0.009% |
| 34 | z | 176 | 0.007% |
| 35 | v | 136 | 0.005% |
| 36 | đ | 43 | 0.002% |
| 37 | j | 2 | 0.000% |
| 38 | ę | 1 | 0.000% |
| 39 | ċ | 0 | 0.000% |
| 40 | ġ | 0 | 0.000% |
| 41 | ŷ | 0 | 0.000% |
| 42 | ƿ | 0 | 0.000% |
| 43 | ᵹ | 0 | 0.000% |
| 44 | ⁊ | 0 | 0.000% |

## 2b. Thorn + eth

þ **85,428** (3.236%) + ð **55,449** (2.100%) = **140,877 letters (5.336%)** — combined they would rank 6th, between d and i, on a merged key.

## 3. Vowels vs consonants; vowel ranking

* Vowels (a e i o u y æ, incl. macron forms): **1,086,668 = 41.16%**
* Consonants: **1,553,410 = 58.84%**

Per-vowel, plain vs macron (raw counts; “combined” = key load when macrons fold):

| vowel | plain | macron | combined | % of all letters |
|---|---:|---:|---:|---:|
| e | 366,469 | 2,328 | 368,797 | 13.969% |
| a | 232,078 | 1,494 | 233,572 | 8.847% |
| o | 154,164 | 956 | 155,120 | 5.876% |
| i | 135,499 | 1,006 | 136,505 | 5.170% |
| æ | 78,573 | 1,081 | 79,654 | 3.017% |
| u | 72,129 | 427 | 72,556 | 2.748% |
| y | 40,187 | 276 | 40,463 | 1.533% |

(macron column for **y** includes ȳ; ŷ = 0. The macron forms together are only 7,568 letters (0.29%) — all from Beowulf, the only length-marked source.)

## 4. Top 30 words (macron-folded, lower-cased; sanity check — yes, this is Old English)

| rank | word | count | | rank | word | count |
|---:|---|---:|---|---:|---|---:|
| 1 | and | 38,359 | | 16 | þam | 4,215 |
| 2 | þæt | 15,071 | | 17 | wæs | 4,205 |
| 3 | on | 13,671 | | 18 | þonne | 3,904 |
| 4 | he | 12,375 | | 19 | hi | 3,657 |
| 5 | þa | 11,664 | | 20 | ic | 3,647 |
| 6 | to | 10,273 | | 21 | ða | 3,572 |
| 7 | þe | 9,639 | | 22 | ðe | 2,882 |
| 8 | his | 6,601 | | 23 | us | 2,789 |
| 9 | ne | 6,535 | | 24 | godes | 2,738 |
| 10 | mid | 6,516 | | 25 | hine | 2,729 |
| 11 | se | 6,135 | | 26 | hit | 2,570 |
| 12 | swa | 6,047 | | 27 | þæs | 2,521 |
| 13 | him | 4,957 | | 28 | of | 2,520 |
| 14 | is | 4,701 | | 29 | man | 2,499 |
| 15 | we | 4,592 | | 30 | þu | 2,408 |

## 5. Token statistics

* Tokens (whitespace/hyphen-separated, punctuation stripped): **594,154**
* Tokens containing **æ** (incl. ǣ): **79,029 = 13.301%** — roughly 1 token in 7.5
* Tokens beginning with **þ/ð**: **90,843 = 15.289%** — driven by þæt/þa/þe/þonne…

## 6. Non-letter characters (counted, excluded from tables above)

| class | pooled count |
|---|---:|
| spaces | 608,466 |
| punct | 16,687 |
| digits | 11,056 |
| other | 0 |

Digits are in-text numerals (patristic citations, law-code sums, roman-numeral counts); ‘other’ = 3 chars. ECHOE plaintext also contains brief Latin rubrics/titles (~2k lines, e.g. *dominica in ramis palmarum*) — retained; they are part of the homiliary.

## 7. Per-source raw letter inventories

* **echoe** — 2,437,665 letters, 549,572 tokens; top: e 13.97%, n 9.76%, a 8.88%, o 5.86%, s 5.54%, d 5.42%; non-a–z letters: ī×8
* **beowulf** — 87,895 letters, 19,312 tokens; top: e 12.25%, n 8.55%, a 6.30%, r 5.95%, o 5.23%, s 5.05%; non-a–z letters: ā×1494, ē×2328, ī×998, ō×956, ū×427, ǣ×1081, ȳ×276
* **pacoroe** — 114,518 letters, 25,270 tokens; top: e 13.27%, n 10.00%, a 8.79%, i 6.32%, o 5.92%, s 5.31%; non-a–z letters: đ×43, ę×1

