# Englisc — FUTO Keyboard layout & dictionary for Old English

A QWERTY-based [FUTO Keyboard](https://futo.org/keyboard) layout for typing
Old English, plus a main dictionary for suggestions and autocorrect.

The layout preserves QWERTY exactly and puts the three Old English letters —
**æ, ð, þ** — at the row ends (the convention used by the built-in Nordic
layouts). Everything else needed for serious OE editing hangs off long-press:

```
q   w  e  r  t  y  u  i  o  p  ð
a   s  d  f  g  h  j  k  l  æ
z   x  c  v  b  n  m     þ
```

Long-press (shown as the hint on the key):

| key        | long-press      | notes                               |
|------------|-----------------|-------------------------------------|
| a e i o u y | ā ē ī ō ū ȳ     | vowel length in student editions    |
| æ          | ǣ               | e.g. *dǣl, sǣ*                      |
| c          | ċ               | palatal marker, e.g. *ċeowan*       |
| g          | ġ               | palatal marker, e.g. *dæġ*          |
| w          | ƿ (wynn)        | diplomatic editions                 |

Why this shape: measured against a 2.64M-letter OE corpus (see [design
notes](#why-this-shape)), æ þ ð are 3.0/3.2/2.1% of letters, so all three get
primary keys; j k q v z sum to 0.05%, so nothing gets demoted and muscle
memory survives.

![Layout preview](docs/preview.svg)

## Installing the layout

Custom layouts ship in FUTO Keyboard **nightly**:

1. Help & feedback → tap the version code several times → enables
   *Developer options* in settings.
2. Developer settings → Custom layouts → add a layout → paste
   [`old-english-qwerty.yaml`](old-english-qwerty.yaml).
3. In the custom-layout editor's **Language** field, enter **`ang`** — it
   registers the layout as an Old English input subtype (switcher identity +
   dictionary binding). Then layout appears in the layout switcher.

## Installing the dictionary

The binary dictionary (AOSP format-v2) is built from the corpus frequencies:

```
python3 stats/wordlist/wordfreq.tsv  # already built; see below
```

Already built: [`dictionary/ang.dict`](dictionary/ang.dict). To install:

1. Make sure the layout is installed with Language `ang` (so the Old English
   language exists and is active).
2. Keyboard settings → **Languages** → *import resource from file* (the entry
   at the bottom of the page) → pick `dictionary/ang.dict`.
3. The importer reads `locale=ang` from the header and registers it as Old
   English's main dictionary. Completions/predictions then draw from it.

Rebuild from scratch with [`tools/build_dict.sh`](tools/build_dict.sh).
Development only; it downloads ~160 MB of Android-framework jars into
`build/` and needs the upstream app source in `app-research/`:

```sh
git clone https://github.com/futo-org/futo-keyboard app-research
tools/build_dict.sh   # ~2 min; writes dictionary/ang.dict
```

## Why this shape

Frequency analysis of a 2.6M-letter corpus of OE prose and verse (Ælfric's
homilies, Beowulf + Finnsburh, Orosius, ChronA, laws — see
[`stats/sources.md`](stats/sources.md) for sources and licenses):

```
e 14.0  n 9.7  a 8.9  o 5.9  s 5.5  d 5.4  i 5.2  r 4.8  t 4.0  l 3.9
h 3.7   m 3.5  g 3.4  þ 3.2  æ 3.0  w 2.8  u 2.8  c 2.6  f 2.4  ð 2.1
y 1.5   b 1.3  ... x 0.08  q 0.03  k 0.01  z 0.007  v 0.005  j 0.000
```

- **æ þ ð keep primary keys** — together 8.3% of all letters. þ and ð are
  *not* merged (reference works distinguish them).
- **Nothing is demoted** — j k q v z sum to ~0.05%; anything else would be
  cannibalizing QWERTY for unmeasurable gain.
- **Macrons are long-press only** — ~0.3% of corpus letters; too rare for keys.

Full tables: [`stats/corpus-frequency.md`](stats/corpus-frequency.md);
machine-readable: [`stats/frequencies.json`](stats/frequencies.json);
word frequencies: [`stats/wordlist/`](stats/wordlist/).

## Repository layout

```
old-english-qwerty.yaml   the layout (paste into the app / contribute upstream)
dictionary/ang.dict       main dictionary, AOSP binary-v2
docs/preview.svg          rendered preview (regenerate with tools/validate.py)
stats/                    corpus provenance, frequency tables, word lists
tools/                    analysis & build scripts (see below)
```

Development tools:

- `tools/validate.py` — parse-checks the YAML against the LayoutSpec rules,
  asserts codepoints, renders the preview.
- `tools/analyze_frequency.py` — corpus cleaning + frequency analysis.
- `tools/render_frequency_tables.py` — regenerates `corpus-frequency.md`.
- `tools/make_wordlist.py` — builds word/lemma frequency lists.
- `tools/build_dict.sh` — builds `dictionary/ang.dict` via FUTO's `dicttool`.
- `tools/stubs/`, `tools/shims/` — compatibility stubs for offline builds.

`reference/` (upstream layouts fork), `app-research/` (keyboard source),
`build/` (jars, intermediates) and `stats/corpus/` (raw text) are untracked
and documented in [`.gitignore`](.gitignore); see `stats/sources.md` for
corpus URLs and how to re-fetch them.

## Contributing upstream

The layout is designed for submission to
[futo-org/futo-keyboard-layouts](https://github.com/futo-org/futo-keyboard-layouts):

1. Copy `old-english-qwerty.yaml` to `LatinScript/old_english_qwerty.yaml`.
2. `mapping.yaml`: under `languages:`, between `alt` and `ar`, add:
   ```yaml
     ang:
       - old_english_qwerty
   ```
3. `names.yaml`: append:
   ```yaml
   ang:
     en: Old English
     ang: Englisc
   ```

Test against the maintainers' checklist before the PR: split layout in
landscape, number row on/off, arrow keys, long-press orderings, action and
contextual bottom-row keys.

## Licensing

Code, layout and docs: [Apache-2.0](LICENSE), matching the upstream layouts
repository.

`dictionary/ang.dict` and the frequency tables in `stats/` are derived from:

- ECHOE corpus (CC–BY-derived homilies corpus; corpus data © its authors,
  used under GPL-3.0) — see `stats/sources.md`
- Project Gutenberg #9701 (Beowulf, public domain)
- PaCorOE (CC BY-SA 4.0)

Source texts are **not** redistributed; `stats/sources.md` lists URLs and
licenses, and `stats/corpus/` (gitignored) is where they live locally.
