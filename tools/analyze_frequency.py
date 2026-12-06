#!/usr/bin/env python3
"""Letter-frequency analysis of Old English corpora for keyboard layout design.

Sources (see sources.md):
  echoe    ECHOE plaintext corpus (anonymous/Wulfstanian homilies, prose)
  beowulf  Project Gutenberg #9701, Harrison & Sharp Beowulf + Finnsburh (poetry)
  pacoroe  PaCorOE CoNLL-U 25k (Orosius, Mark, ChronA, Ælfric, laws; prose)

Outputs: corpus-frequency.md, frequencies.json ; prints summary to stdout.
"""
import json
import re
import glob
import os
import unicodedata
from collections import Counter
from datetime import date, timezone

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = os.path.join(ROOT, "stats")
CORPUS = os.path.join(BASE, "corpus")

META = {
    "echoe": {
        "url": "https://github.com/ECHOEProject/echoe (plaintext/ directory)",
        "note": "Electronic Corpus of Anonymous Homilies in Old English; normalized OE, length-unmarked. GPL-3.0.",
    },
    "beowulf": {
        "url": "https://www.gutenberg.org/ebooks/9701 (txt: /cache/epub/9701/pg9701.txt)",
        "note": "Harrison & Sharp, Beowulf + Fight at Finnsburh, 4th ed. OE text with length marks (long y printed ŷ). Public domain.",
    },
    "pacoroe": {
        "url": "https://github.com/jamartina/Old_English_Character_Embeddings (PaCorOE_CoNLL-U_25K.conllu)",
        "note": "Parsed Corpus of Old English sample (Orosius, St Mark, ChronA, Ælfric, laws); token forms are length-unmarked.",
    },
}

FILES = {"echoe": None, "beowulf": "pg9701_beowulf_finnsburh.txt", "pacoroe": "pacoroe_25k.conllu"}

# ---------------------------------------------------------------- cleaners
def clean_echoe():
    out, bad, tot = [], 0, 0
    for p in sorted(glob.glob(os.path.join(CORPUS, "echoe", "*.txt"))):
        with open(p, encoding="utf-8") as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                tot += 1
                m = re.match(r"^[0-9a-z]+(?:\.[0-9a-z]+)*\s*:\s?", line)
                if m:
                    out.append(line[m.end():])
                else:
                    bad += 1
                    out.append(line)
    return " ".join(out), {"lines": tot, "nonnumbered_lines": bad, "files": len(glob.glob(os.path.join(CORPUS, "echoe", "*.txt")))}


def _is_heading(line):
    alpha = [c for c in line if c.isalpha()]
    return bool(alpha) and all(c.isupper() for c in alpha)


def clean_beowulf():
    with open(os.path.join(CORPUS, "pg9701_beowulf_finnsburh.txt"), encoding="utf-8") as fh:
        lines = fh.read().splitlines()
    # 1-based inclusive: Beowulf text 434..3795, Finnsburh 3796..3848
    seg, headings = [], 0
    for i in range(434, 3849):
        line = lines[i - 1]
        if _is_heading(line):
            headings += 1
            continue
        line = re.sub(r"^\s*\d+\s+", "", line)  # strip printed line numbers
        seg.append(line.strip())
    return " ".join(x for x in seg if x), {"headings_removed": headings, "source_lines": 3849 - 434 + 1}


def clean_pacoroe():
    out = 0
    texts = []
    with open(os.path.join(CORPUS, "pacoroe_25k.conllu"), encoding="utf-8") as fh:
        for line in fh:
            if line.startswith("# text = "):
                body = re.sub(r"^(?:#\s*text\s*=\s*)+", "", line[len("# text = "):].strip())
                if body:
                    texts.append(body)
                    out += 1
    return " ".join(texts), {"sentences": out}


# ---------------------------------------------------------------- analysis
def classify_stream(text):
    """Count letters / spaces / punctuation / digits / other on NFC-lowered text."""
    counts = Counter()
    for c in text:
        cat = unicodedata.category(c)
        if cat.startswith("L"):
            counts["letters"] += 1
        elif cat.startswith("Z") or c.isspace():
            counts["spaces"] += 1
        elif cat.startswith("P"):
            counts["punct"] += 1
        elif cat.startswith("N"):
            counts["digits"] += 1
        else:
            counts["other"] += 1
    return counts


def fold_char(c):
    """Fold macrons/diacritics to plain OE alphabet; ᵹ->g, ƿ->w."""
    special = {"ᵹ": "g", "ƿ": "w"}
    if c in special:
        return special[c]
    d = unicodedata.normalize("NFD", c)
    stripped = "".join(ch for ch in d if not unicodedata.category(ch).startswith("M"))
    return unicodedata.normalize("NFC", stripped)


def letter_counts(text):
    return Counter(c for c in text if unicodedata.category(c).startswith("L"))


def tokens_of(text, letter_re):
    return re.findall(letter_re, text)


def pct(n, d):
    return round(100.0 * n / d, 3) if d else 0.0


def main():
    texts, infos = {}, {}
    texts["echoe"], infos["echoe"] = clean_echoe()
    texts["beowulf"], infos["beowulf"] = clean_beowulf()
    texts["pacoroe"], infos["pacoroe"] = clean_pacoroe()

    lowered, letter_counters, fold_counters, class_counts, token_counts = {}, {}, {}, {}, {}
    for name, raw in texts.items():
        low = unicodedata.normalize("NFC", raw).lower()
        lowered[name] = low
        letter_counters[name] = letter_counts(low)
        fold_counters[name] = Counter()
        for c, n in letter_counters[name].items():
            fold_counters[name][fold_char(c)] += n
        class_counts[name] = classify_stream(low)

    # sanity: non-trivial OE in every source
    for name in texts:
        lc = letter_counters[name]
        assert sum(lc.values()) > 50_000, f"{name}: too few letters ({sum(lc.values())})"
        assert lc.get("æ", 0) > 500 and lc.get("þ", 0) + lc.get("ð", 0) > 500, f"{name}: does not look like OE"

    pooled_letters = sum((letter_counters[n] for n in texts), Counter())
    pooled_fold = sum((fold_counters[n] for n in texts), Counter())
    pooled_class = sum((class_counts[n] for n in texts), Counter())

    # tokenization on folded alphabet (macron-folded, lowercased)
    alphabet = "".join(sorted(pooled_fold))
    letter_re = re.compile(f"[{alphabet}]+")

    def folded_text(name):
        out = []
        for c in lowered[name]:
            out.append(fold_char(c) if unicodedata.category(c).startswith("L") else " ")
        return "".join(out)

    toks = {n: tokens_of(folded_text(n), letter_re) for n in texts}
    pooled_toks = [t for n in texts for t in toks[n]]

    top_words = Counter(pooled_toks).most_common(40)
    n_toks = len(pooled_toks)
    tok_ae = sum(1 for t in pooled_toks if "æ" in t)
    tok_thord_start = sum(1 for t in pooled_toks if t[:1] in ("þ", "ð"))

    VOWELS = ["a", "e", "i", "o", "u", "y", "æ"]
    MACRON_OF = {"a": "ā", "e": "ē", "i": "ī", "o": "ō", "u": "ū", "y": "ȳ", "æ": "ǣ"}
    Y_EXTRA = "ŷ"  # H&S long y

    def vowel_table(counts, total):
        rows = []
        for v in VOWELS:
            plain = counts.get(v, 0)
            mac = counts.get(MACRON_OF[v], 0) + (counts.get(Y_EXTRA, 0) if v == "y" else 0)
            rows.append({"vowel": v, "plain": plain, "macron": mac, "combined": plain + mac,
                         "pct": pct(plain + mac, total)})
        return rows

    result = {
        "meta": {
            "generated": date.today().isoformat(),
            "sources": {n: {**META[n], **infos[n],
                             "bytes": (sum(os.path.getsize(p) for p in glob.glob(os.path.join(CORPUS, "echoe", "*.txt")))
                                        if n == "echoe" else os.path.getsize(os.path.join(CORPUS, FILES[n]))),
                             "letters": sum(letter_counters[n].values()),
                             "tokens": len(toks[n])} for n in texts},
        },
        "raw_letters": {n: letter_counters[n] for n in texts} | {"pooled": pooled_letters},
        "folded_letters": {n: fold_counters[n] for n in texts} | {"pooled": pooled_fold},
        "char_classes": {n: class_counts[n] for n in texts} | {"pooled": pooled_class},
    }

    # ---- console summary + MD -------------------------------
    total_letters = sum(pooled_fold.values())
    print(f"total letters (folded pool): {total_letters}, tokens: {n_toks}")
    for n in texts:
        print(f"  {n:8s} letters={sum(letter_counters[n].values()):>9,} tokens={len(toks[n]):>8,} info={infos[n]}")

    print("\nFolded frequency (pooled), desc:")
    for c, n in pooled_fold.most_common():
        print(f"  {c} {n:>9,} {pct(n, total_letters):7.3f}%")

    th = pooled_fold["þ"] + pooled_fold["ð"]
    print(f"\nþ+ð combined: {th:,} = {pct(th, total_letters)}%  (þ {pct(pooled_fold['þ'], total_letters)}%, ð {pct(pooled_fold['ð'], total_letters)}%)")

    vowels_sum = sum(r["combined"] for r in vowel_table(pooled_fold, total_letters))
    print(f"vowel subtotal {vowels_sum:,} ({pct(vowels_sum, total_letters)}%)  consonant subtotal {total_letters - vowels_sum:,} ({pct(total_letters - vowels_sum, total_letters)}%)")

    print("\nTop 20 words:", top_words[:20])
    print(f"\ntokens={n_toks:,}  with æ: {tok_ae:,} ({pct(tok_ae, n_toks)}%)  start þ/ð: {tok_thord_start:,} ({pct(tok_thord_start, n_toks)}%)")

    # non-letter inventory note
    print("\nchar classes (pooled):", dict(pooled_class))
    extra_letters = [c for c in pooled_letters if c not in "abcdefghijklmnopqrstuvwxyzæðþ" and c not in MACRON_OF.values() and c != "ŷ"]
    print("unexpected letter chars:", {c: pooled_letters[c] for c in extra_letters})

    # ---------------------------------------------------------------- JSON
    vowel_rows_raw = vowel_table(pooled_letters, sum(pooled_letters.values()))
    vowel_rows_fold = vowel_table(pooled_fold, total_letters)
    result["derived"] = {
        "thorn_plus_eth": {"th": pooled_fold["þ"], "eth": pooled_fold["ð"], "combined": th, "pct": pct(th, total_letters)},
        "vowel_subtotal_folded": {"count": vowels_sum, "pct": pct(vowels_sum, total_letters)},
        "consonant_subtotal_folded": {"count": total_letters - vowels_sum, "pct": pct(total_letters - vowels_sum, total_letters)},
        "vowel_table_folded": vowel_rows_fold,
        "vowel_table_raw": vowel_rows_raw,
        "top_words": top_words,
        "tokens": {"total": n_toks, "with_ae": tok_ae, "with_ae_pct": pct(tok_ae, n_toks),
                    "start_thorn_eth": tok_thord_start, "start_thorn_eth_pct": pct(tok_thord_start, n_toks)},
    }
    with open(os.path.join(BASE, "frequencies.json"), "w", encoding="utf-8") as fh:
        json.dump(result, fh, ensure_ascii=False, indent=1)
    print("\nwrote frequencies.json")


if __name__ == "__main__":
    main()
