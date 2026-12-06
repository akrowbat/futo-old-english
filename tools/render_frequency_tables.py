#!/usr/bin/env python3
"""Render stats/corpus-frequency.md from frequencies.json."""
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(ROOT, "stats")
with open(os.path.join(BASE, "frequencies.json"), encoding="utf-8") as fh:
    D = json.load(fh)

raw = D["raw_letters"]["pooled"]
fold = D["folded_letters"]["pooled"]
TOTAL = sum(fold.values())  # identical to raw letter total (1:1 char map)
cls = D["char_classes"]["pooled"]
der = D["der"] if "der" in D else D["derived"]
srcmeta = D["meta"]["sources"]

REQUIRED = list("abcdefghijklmnopqrstuvwxyz") + ["æ", "þ", "ð", "ċ", "ġ", "ƿ", "ᵹ", "⁊", "đ", "ę"]
MACRONS = ["ā", "ē", "ī", "ō", "ū", "ȳ", "ǣ", "ŷ"]
REQUIRED_RAW = REQUIRED + MACRONS


def row(letter, count, denom):
    return f"| {letter} | {count:,} | {100*count/denom:.3f}% |" if count else f"| {letter} | 0 | 0.000% |"


lines = []
A = lines.append
A("# Old English — letter & word frequency analysis")
A("")
A("_Generated " + D["meta"]["generated"] + " from the corpora in `corpus/` (see `sources.md`). "
  "Case-folded; punctuation/whitespace/digits excluded from letter counts (totals in §6)._")
A("")
tl = sum(v["letters"] for v in srcmeta.values())
tt = sum(v["tokens"] for v in srcmeta.values())
A("## Corpus overview")
A("")
A("| source | genre | raw size | letters | tokens |")
A("|---|---|---:|---:|---:|")
genre = {"echoe": "prose — anonymous & Wulfstanian homilies, hagiography",
         "beowulf": "poetry — Beowulf + Finnsburh Fragment",
         "pacoroe": "prose — Orosius, St Mark, ChronA, Ælfric, laws"}
for k in ("echoe", "beowulf", "pacoroe"):
    v = srcmeta[k]
    A(f"| {k} | {genre[k]} | {v['bytes']:,} B | {v['letters']:,} | {v['tokens']:,} |")
A(f"| **pooled** | | | **{tl:,}** | **{tt:,}** |")
A("")

# ---------------------------------------------------------------- 1 folded
A("## 1. Normalized-alphabet frequency (macrons folded into plain vowels) — **key-load table**")
A("")
A("Macron vowels (ā ē ī ō ū ȳ ǣ), ċ/ġ, đ, ę folded onto their base letter; ᵹ→g, ƿ→w.")
A("")
A("| rank | letter | count | % of letters |")
A("|---:|---|---:|---:|")
for i, (c, n) in enumerate(sorted(fold.items(), key=lambda kv: (-kv[1], kv[0])), 1):
    A(f"| {i} | {c} | {n:,} | {100*n/TOTAL:.3f}% |")
missing = [c for c in "abcdefghijklmnopqrstuvwxyzæþð" if c not in fold]
if missing:
    A("")
    A(f"Absent from corpus entirely: {' '.join(missing)}")
A("")

# ---------------------------------------------------------------- 2 raw
A("## 2. Raw letter frequency — length marks kept distinct")
A("")
A("Includes every character classified as a letter; explicit zero rows for the"
  " letters requested but not present in these normalized editions")
A("(ċ, ġ dotted forms; ƿ wynn; ᵹ insular g; ⁊ Tironian *and*; ŷ — this corpus prints long y as ȳ).")
A("")
A("| rank | letter | count | % of letters |")
A("|---:|---|---:|---:|")
allraw = {c: raw.get(c, 0) for c in dict.fromkeys(REQUIRED_RAW + sorted(raw))}
for i, (c, n) in enumerate(sorted(allraw.items(), key=lambda kv: (-kv[1], kv[0])), 1):
    A(f"| {i} | {c} | {n:,} | {100*n/TOTAL:.3f}% |")
A("")

# ---------------------------------------------------------------- 3 thorn/eth
t, e_ = fold["þ"], fold["ð"]
th = der["thorn_plus_eth"]
A("## 2b. Thorn + eth")
A("")
A(f"þ **{t:,}** ({100*t/TOTAL:.3f}%) + ð **{e_:,}** ({100*e_/TOTAL:.3f}%) = "
  f"**{th['combined']:,} letters ({th['pct']}%)** — combined they would rank 6th, between d and i, on a merged key.")
A("")

# ---------------------------------------------------------------- 4 vowels
A("## 3. Vowels vs consonants; vowel ranking")
A("")
vs, cs = der["vowel_subtotal_folded"], der["consonant_subtotal_folded"]
A(f"* Vowels (a e i o u y æ, incl. macron forms): **{vs['count']:,} = {vs['pct']}%**")
A(f"* Consonants: **{cs['count']:,} = {cs['pct']}%**")
A("")
A("Per-vowel, plain vs macron (raw counts; “combined” = key load when macrons fold):")
A("")
A("| vowel | plain | macron | combined | % of all letters |")
A("|---|---:|---:|---:|---:|")
for r in sorted(der["vowel_table_raw"], key=lambda r: -r["combined"]):
    A(f"| {r['vowel']} | {r['plain']:,} | {r['macron']:,} | {r['combined']:,} | {r['pct']:.3f}% |")
A("")
A("(macron column for **y** includes ȳ; ŷ = 0. The macron forms together are only "
  f"{sum(r['macron'] for r in der['vowel_table_raw']):,} letters"
  f" ({100*sum(r['macron'] for r in der['vowel_table_raw'])/TOTAL:.2f}%) — all from Beowulf, the only length-marked source.)")
A("")

# ---------------------------------------------------------------- 5 words
A("## 4. Top 30 words (macron-folded, lower-cased; sanity check — yes, this is Old English)")
A("")
A("| rank | word | count | | rank | word | count |")
A("|---:|---|---:|---|---:|---|---:|")
tw = der["top_words"][:30]
for i in range(15):
    w1, n1 = tw[i]
    w2, n2 = tw[i + 15]
    A(f"| {i+1} | {w1} | {n1:,} | | {i+16} | {w2} | {n2:,} |")
A("")

# ---------------------------------------------------------------- 6 token stats
ts = der["tokens"]
A("## 5. Token statistics")
A("")
A(f"* Tokens (whitespace/hyphen-separated, punctuation stripped): **{ts['total']:,}**")
A(f"* Tokens containing **æ** (incl. ǣ): **{ts['with_ae']:,} = {ts['with_ae_pct']}%** — roughly 1 token in 7.5")
A(f"* Tokens beginning with **þ/ð**: **{ts['start_thorn_eth']:,} = {ts['start_thorn_eth_pct']}%** — driven by þæt/þa/þe/þonne…")
A("")

# ---------------------------------------------------------------- 7 classes
A("## 6. Non-letter characters (counted, excluded from tables above)")
A("")
A("| class | pooled count |")
A("|---|---:|")
for k in ("spaces", "punct", "digits", "other"):
    A(f"| {k} | {cls.get(k, 0):,} |")
A("")
A("Digits are in-text numerals (patristic citations, law-code sums, roman-numeral counts); "
  "‘other’ = 3 chars. ECHOE plaintext also contains brief Latin rubrics/titles (~2k lines, e.g. *dominica in ramis palmarum*) — retained; they are part of the homiliary.")
A("")
A("## 7. Per-source raw letter inventories")
A("")
for k in ("echoe", "beowulf", "pacoroe"):
    cc = D["raw_letters"][k]
    tot = sum(cc.values())
    extras = {c: n for c, n in cc.items() if c not in "abcdefghijklmnopqrstuvwxyzæðþ"}
    top = ", ".join(f"{c} {100*n/tot:.2f}%" for c, n in sorted(cc.items(), key=lambda kv: -kv[1])[:6])
    A(f"* **{k}** — {tot:,} letters, {srcmeta[k]['tokens']:,} tokens; top: {top}; non-a–z letters: "
      + (", ".join(f"{c}×{n}" for c, n in sorted(extras.items())) or "none"))
A("")

with open(os.path.join(BASE, "corpus-frequency.md"), "w", encoding="utf-8") as fh:
    fh.write("\n".join(lines) + "\n")
print("wrote corpus-frequency.md", len(lines), "lines")
