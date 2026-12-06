#!/usr/bin/env python3
"""Build a case/macron-folded word-frequency list from the OE corpus.

Reuses the validated cleaners from stats/analyze.py, then tokenizes for
keyboard-dictionary use. Folding = plain-typing surface forms:
macrons -> plain vowel, đ->ð, wynn->w; æ ð þ kept (real keys).

Output: stats/wordlist/wordfreq.tsv + lemmas.tsv (form<TAB>count, desc).
"""
import csv
import re
import sys
import unicodedata
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "tools"))
import analyze_frequency as analyze  # noqa: E402  (provides clean_echoe/beowulf/pacoroe, CORPUS)

OUTDIR = ROOT / "stats" / "wordlist"

FOLD = str.maketrans(
    "āēīōūȳǣĀĒĪŌŪȲǢđƿ",
    "aeiouyaAEIOUYAðw",
)
TOKEN_RE = re.compile(r"[a-zæðþ]+")

def tokens(text: str) -> list:
    text = unicodedata.normalize("NFC", text).translate(FOLD).lower()
    return TOKEN_RE.findall(text)

def main() -> int:
    parts = {
        "echoe": Counter(tokens(analyze.clean_echoe()[0])),
        "beowulf": Counter(tokens(analyze.clean_beowulf()[0])),
        "pacoroe": Counter(tokens(analyze.clean_pacoroe()[0])),
    }

    print(f"{'source':<9}{'tokens':>10}{'forms':>8}")
    for name, c in parts.items():
        print(f"{name:<9}{sum(c.values()):>10,}{len(c):>8,}")

    merged = Counter()
    for c in parts.values():
        merged.update(c)
    total = sum(merged.values())

    OUTDIR.mkdir(parents=True, exist_ok=True)
    with open(OUTDIR / "wordfreq.tsv", "w", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t")
        for word, n in merged.most_common():
            w.writerow([word, n])

    # CoNLL-U lemma column, folded the same way (curiosity + future lemma dict)
    lemma = Counter()
    for line in (Path(analyze.CORPUS) / "pacoroe_25k.conllu").read_text(
            encoding="utf-8", errors="replace").splitlines():
        if not line or line.startswith("#"):
            continue
        cols = line.split("\t")
        if len(cols) > 3 and cols[0].isdigit():
            lemma.update(tokens(cols[2]))
    with open(OUTDIR / "lemmas.tsv", "w", encoding="utf-8") as f:
        w = csv.writer(f, delimiter="\t")
        for word, n in lemma.most_common():
            w.writerow([word, n])

    print(f"\nmerged: {total:,} tokens, {len(merged):,} distinct forms")
    print("coverage by top-N forms (folded):")
    running, items, mi = 0, merged.most_common(), 0
    for mark in (1000, 2000, 5000, 10000, 20000, len(items)):
        while mi < min(mark, len(items)):
            running += items[mi][1]
            mi += 1
        print(f"  top {mi:>6,}: {running / total:6.1%} of tokens")
    print(f"hapax legomena: {sum(1 for _, n in items if n == 1):,}")
    print(f"\nwrote {OUTDIR}/wordfreq.tsv and lemmas.tsv")
    return 0

if __name__ == "__main__":
    sys.exit(main())
