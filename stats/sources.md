# Corpus sources & provenance

Collected 2026-12-04. Raw files preserved under `corpus/`. All three sources are genuine Old English
(normalized orthography with æ þ ð); no Modern English translations were counted. Analysis:
`analyze.py` → `frequencies.json`; tables: `corpus-frequency.md`.

| # | source | file(s) in `corpus/` | raw size | letters¹ | tokens¹ | license |
|---|---|---|---:|---:|---:|---|
| 1 | ECHOE — Electronic Corpus of Anonymous Homilies in Old English (Rudolf, Langeslag, Rauch, Lemmerz, Josfeld, Rau, Vollbrecht, Klose et al., Univ. Göttingen) | `echoe/*.txt` (337 files) | 3,550,232 B | 2,437,665 | 549,572 | GPL-3.0 |
| 2 | Project Gutenberg #9701 — *Beowulf* + *Fight at Finnsburh*, Harrison & Sharp 4th ed. (OE text with length marks) | `pg9701_beowulf_finnsburh.txt` | 959,395 B | 87,895 | 19,312 | Public domain |
| 3 | PaCorOE 25k UD treebank text layer — Martín Arista & Metola Rodríguez; texts from ParCorOEv3 (Nerthus Project, Univ. La Rioja): Orosius, St Mark, ChronA, Ælfric I, Laws | `pacoroe_25k.conllu` | 2,222,808 B | 114,518 | 25,270 | CC BY-SA 4.0 (treebank) |
| | **pooled** | | **6,732,435 B** | **2,640,078** | **594,154** | |

¹ After cleaning, as counted by `analyze.py`.

## URLs

1. ECHOE: https://github.com/ECHOEProject/echoe — `plaintext/` directory (sparse-checked out).
   Cite via repo `CITATION.cff` / https://echoe.uni-goettingen.de
2. Gutenberg: page https://www.gutenberg.org/ebooks/9701 — plain text
   https://www.gutenberg.org/cache/epub/9701/pg9701.txt
3. PaCorOE treebank: https://github.com/jamartina/Old_English_Character_Embeddings — file
   `PaCorOE_CoNLL-U_25K.conllu`; underlying texts: ParCorOEv3, https://www.nerthusproject.com

## Rejected / unused candidates

* Gutenberg #38334 *Homilies of the Anglo-Saxon Church* (Ælfric, Thorpe) — English translation only
  (zero `þ` in body); discarded.
* sacred-texts.com Anglo-Saxon section — no machine-readable OE prose found beyond what the above cover.
* people.ucalgary.ca/~mmcgilli Labyrinth poetry pages — HTTP 403/SSL failures (server-side); superseded by #9701 for poetry.
* heorot.dk Beowulf OE text — fetched OK but redundant with #9701; not used.
* Toronto DOE corpus / OTA YCOE — not publicly fetchable without registration in the time available; ECHOE+PaCorOE already give ~2.64 M letters of prose+poetry.

## Cleaning applied (see `analyze.py`)

* **ECHOE**: strip per-line witness/section prefixes (`32.9.1:`, `407.a.1:`, tolerant of space before
  colon). Latin rubrics/titles retained (authentic part of the homiliary). Orthography: normalized,
  length-unmarked (no macrons); uses þ and ð distinctively.
* **Beowulf (#9701)**: lines 434–3848 only (the two OE texts); all-caps section headings removed;
  printed line numbers stripped; everything after (names list, notes, glossaries) excluded. Length
  marks present: ā ē ī ō ū ȳ ǣ (no ŷ in this printing).
* **PaCorOE**: `# text = ` lines only (1,702 sentences; 3 lines with a doubled prefix de-duplicated).
  Token forms are length-unmarked; uses đ (43×, = ð variant) and ę (1×).
* All: NFC-normalize, casefold. Letters = Unicode category L*; spaces/punct/digit totals in
  `corpus-frequency.md` §6. 11,056 digit chars (in-text numerals: patristic citations, law sums,
  roman-numeral counts) and 16,687 punct chars excluded from letter statistics.
