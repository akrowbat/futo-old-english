#!/usr/bin/env python3
"""Validate old-english-qwerty.yaml against the FUTO LayoutSpec rules and
render preview.svg. Cross-checks characters against stats/frequencies.json.

Exit code 0 = all checks passed.
"""
import json
import os
import sys

import yaml

LAYOUT = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                      "old-english-qwerty.yaml")
FREQ = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                    "stats", "frequencies.json")

# Expected primary keys per row (the QWERTY skeleton + row-end OE letters).
EXPECTED_ROWS = [
    list("qwertyuiop") + ["ð"],
    list("asdfghjkl") + ["æ"],
    list("zxcvbnm") + ["þ"],
]

# moreKeys: char -> codepoint (assigned by Unicode, not us); checked exactly so
# homoglyphs/miskeys can't slip through.
MOREKEYS = {
    "a": {"ā": 0x0101},
    "c": {"ċ": 0x010B},
    "e": {"ē": 0x0113},
    "g": {"ġ": 0x0121},
    "i": {"ī": 0x012B},
    "o": {"ō": 0x014D},
    "u": {"ū": 0x016B},
    "w": {"ƿ": 0x01BF},  # wynn
    "y": {"ȳ": 0x0233},
    "æ": {"ǣ": 0x01E3},
}
PRIMARY_OE = {"ð": 0x00F0, "þ": 0xFE, "æ": 0xE6}

def main() -> int:
    errors, warnings = [], []

    with open(LAYOUT, encoding="utf-8") as f:
        kb = yaml.safe_load(f)

    # -- structure ------------------------------------------------------
    if list(kb.keys())[0] != "name":
        errors.append("first key must be `name`")
    if kb.get("name") != "Englisc":
        errors.append(f"name: expected Englisc, got {kb.get('name')!r}")
    if "languages" not in kb:
        errors.append("missing languages")
    rows = kb["rows"]
    if len(rows) != 3:
        errors.append(f"expected 3 rows, got {len(rows)}")
    if any(set(r) != {"letters"} for r in rows):
        errors.append("every row must define exactly `letters`")

    # -- primary keys ----------------------------------------------------
    prim = []
    for i, row in enumerate(rows):
        keys = row["letters"]
        row_primary = []
        for k in keys:
            if isinstance(k, str):
                primary, more = k, []
            elif isinstance(k, list):
                primary, more = k[0], k[1:]
            else:
                errors.append(f"row {i}: unexpected key spec {k!r}")
                continue
            if len(primary) != 1:
                errors.append(f"row {i}: primary {primary!r} is not a single char")
            if any(len(m) != 1 for m in more):
                errors.append(f"row {i}: moreKey in {k!r} is not a single char")
            row_primary.append(primary)
        prim.append(row_primary)
        exp = EXPECTED_ROWS[i]
        if row_primary != exp:
            errors.append(f"row {i}: {row_primary} != expected {exp}")

    flat = [p for r in prim for p in r]
    if len(flat) != len(set(flat)):
        errors.append("duplicate primary keys")
    latin = set("abcdefghijklmnopqrstuvwxyz")
    if not latin <= set(flat):
        errors.append(f"missing Latin letters: {sorted(latin - set(flat))}")
    for ch, cp in PRIMARY_OE.items():
        if ch not in flat:
            errors.append(f"primary OE letter {ch!r} missing")
        if ord(ch) != cp:
            errors.append(f"{ch!r} has unexpected codepoint {ord(ch):#x}")

    # -- moreKeys --------------------------------------------------------
    for i, row in enumerate(rows):
        for k in row["letters"]:
            if not isinstance(k, list):
                continue
            base, more = k[0], k[1:]
            want = MOREKEYS.get(base, {})
            got = dict.fromkeys(more)
            if base in MOREKEYS:
                if list(want) != list(got):
                    errors.append(
                        f"{base!r}: moreKeys {more} != expected {list(want)}")
                for m in more:
                    if ord(m) != MOREKEYS[base][m]:
                        errors.append(
                            f"{m!r} has unexpected codepoint {ord(m):#x}")
            elif more:
                errors.append(f"{base!r}: unexpected moreKeys {more}")
    declared = {m for v in MOREKEYS.values() for m in v}
    if declared & set(flat):
        errors.append("a moreKey also appears as a primary key")

    # -- corpus cross-check ----------------------------------------------
    try:
        with open(FREQ, encoding="utf-8") as f:
            freq = json.load(f)
        counts = freq["raw_letters"]["pooled"]
        total = sum(counts.values())
        print(f"corpus: {total:,} letters")
        for ch in sorted(declared | set(PRIMARY_OE), key=ord):
            c = counts.get(ch, 0)
            tag = "primary" if ch in PRIMARY_OE else "morekey"
            print(f"  {ch} U+{ord(ch):04X} {tag:<7} {c:>8}  ({c / total:.2%})")
            if c == 0:
                warnings.append(f"{ch!r} absent from corpus")
    except OSError as e:
        warnings.append(f"no corpus stats ({e}); skipping cross-check")

    # -- report -----------------------------------------------------------
    for w in warnings:
        print(f"WARN: {w}")
    for e in errors:
        print(f"ERROR: {e}")
    if errors:
        return 1

    print("\nlayout:")
    labels = {"$symbols": "sym", "$space": "space", "$enter": "enter"}
    for row in rows:
        cells = []
        for k in row["letters"]:
            base, more = (k, []) if isinstance(k, str) else (k[0], k[1:])
            cells.append(f"{base}{':' + ','.join(more) if more else ''}")
        print("  " + " ".join(f"{c:<6}" for c in cells))

    render_svg(rows)
    print("\nwrote preview.svg")
    return 0

def render_svg(rows: list) -> None:
    """Simple flat render: 3 letter rows + a default-style bottom row.
    moreKeys shown as small sub-scripts, like FUTO's hints."""
    key, gap, pad = 64, 6, 10
    top_h, bot_h = 56, 46
    top_pad = 34  # title strip

    def rowspec(row):
        out = []
        for k in row["letters"]:
            base, more = (k, []) if isinstance(k, str) else (k[0], k[1:])
            out.append((base, ",".join(more)))
        return out

    top = rowspec(rows[0])
    mid = rowspec(rows[1])
    bot = rowspec(rows[2])
    bottom = [("sym", ""), (",", ""), ("space", ""), (".", ""), ("&#9166;", "")]

    ncols = len(top)
    width = pad * 2 + ncols * key + (ncols - 1) * gap
    height = top_pad + 3 * (top_h + gap) + bot_h + pad
    # center narrower rows
    def xoff(n):
        return pad + (width - 2 * pad - n * key - (n - 1) * gap) / 2

    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width:.0f}" '
        f'height="{height:.0f}" viewBox="0 0 {width:.0f} {height:.0f}" '
        'font-family="sans-serif">',
        '<rect width="100%" height="100%" rx="14" fill="#202124"/>',
        f'<text x="{width / 2:.0f}" y="22" fill="#e8eaed" font-size="13" '
        'text-anchor="middle">Englisc &#183; Old English (QWERTY-based) '
        '&#183; FUTO Keyboard</text>',
    ]

    def emit(row, y, h, x0, bottom_row=False):
        for i, (base, more) in enumerate(row):
            x = x0 + i * (key + gap)
            fill = "#3c4043" if not bottom_row else "#2f3033"
            parts.append(
                f'<rect x="{x:.1f}" y="{y}" width="{key}" height="{h}" '
                f'rx="8" fill="{fill}"/>')
            fs = 11 if base in ("space", "sym") else 20
            dy = h / 2 + 5 if not more else h / 2 - 1
            parts.append(
                f'<text x="{x + key / 2:.1f}" y="{y + dy:.1f}" '
                f'fill="#e8eaed" font-size="{fs}" text-anchor="middle">'
                f'{base}</text>')
            if more:
                parts.append(
                    f'<text x="{x + key - 6:.1f}" y="{y + h - 6:.1f}" '
                    f'fill="#9aa0a6" font-size="11" text-anchor="end">'
                    f'{more}</text>')

    y = top_pad
    for row in (top, mid, bot):
        n = len(row)
        emit(row, y, top_h, xoff(n))
        y += top_h + gap
    emit(bottom, y, bot_h, xoff(len(bottom)), bottom_row=True)

    # legend strip
    parts.append(
        f'<text x="{pad}" y="{height - 4:.0f}" fill="#9aa0a6" font-size="10">'
        'long-press vowels for macrons &#183; c &#267; g &#289; w &#447;'
        '</text>')
    parts.append("</svg>")
    with open(os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
                           "docs", "preview.svg"), "w", encoding="utf-8") as f:
        f.write("\n".join(parts))

if __name__ == "__main__":
    sys.exit(main())
