# Gators

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24443054.svg)](https://doi.org/10.5281/zenodo.24443054)

Galician Tool for Rhyme and Stanza · 🐊

Gators finds the rhymes of Galician poems and assigns verse, stanza and poem
types. It transcribes each line with
[Trasgo](https://github.com/compellit/trasgo), takes the rhyme from the
stressed vowel of the line's last word, groups lines into assonant and
consonant rhymes, and scores each stanza and poem against 52 stanza types and
10 poem types, defined in `src/gators_verse/data/` and listed in
[`docs/STANZA_AND_POEM_TYPES.md`](docs/STANZA_AND_POEM_TYPES.md#types).

Stanza and poem types depend on meter (an `abba` quatrain is a redondilla in
octosyllables and a cuarteto in hendecasyllables), and rhyme detection is more
accurate on normalized spelling. Both meter and normalization come from
[Gama](https://github.com/compellit/gama), installed as an optional
extra. **Without Gama and without meter in the input, stanza and poem
types will be mostly wrong** (see [Evaluation](#evaluation)): install
`gators-verse[gama]` if you need them.

## Installation

```bash
git clone https://github.com/compellit/gators
cd gators
pip install ".[gama]"     # or: pip install . (without gama-verse)
gama-verse-download       # gama-verse's data files
```
This installs `trasgo` and `gama-verse` from GitHub, as they are not on PyPI yet.

Python 3.10 or later is required.

## Usage

### Command line

A poem in plain text, one verse per line, with a blank line between stanzas:

```bash
gators-verse poem.txt
gators-verse poem.txt -o poem.tsv
cat poem.txt | gators-verse
```

Several poems, or poems with their meter, go in a table (a `.tsv` file) with
one row per verse:

| Column | Content | Required |
|---|---|---|
| `poem_id` | poem identifier | yes |
| `stanza_n` | stanza number; consecutive lines with the same number form a stanza | yes |
| `text` | the verse | yes |
| `metrical_syllables` | syllable count, e.g. `8` | no |
| `stressed_syllables` | stressed syllables, e.g. `3 7`; only used for the experimental `verse_type` | no |

Other column names can be given with `--poem-column`, `--stanza-column`,
`--text-column`, `--syllable-column` and `--stress-column`; other columns are
copied to the output.

With `gama-verse` installed, Gators uses Gama to normalize the spelling of each
poem and, if the input has no syllable count, to scan it. `--no-gama` turns this off.

The syllable count, from the input or from Gama, is used for stanza and
poem types, and to write the rhyme letters of long lines in uppercase. Rhyme
detection does not use stresses: the stressed vowel where the rhyme starts
comes from Trasgo's transcription.

`--stanza-scores` and `--poem-scores` write the score of every stanza and poem
type considered, to see why a type was chosen.

### Output

A TSV with the input columns and:

| Column | Content |
|---|---|
| `normalized_text` | the verse after Gama's spelling normalization (with `gama-verse` only) |
| `metrical_syllables`, `stressed_syllables` | Gama's metrical syllable count and stressed syllables, added when `gama-verse` is installed and the input has no syllable column |
| `transcription` | Trasgo's transcription, used for rhyme |
| `rhyme` | rhyme letter, uppercase for lines of 9 syllables or more (arte maior) when the meter is known; `-` for unrhymed lines |
| `rhyme_ending` | the transcribed ending, from the stressed vowel of the last word |
| `rhyme_vowels` | its stressed and last vowels, compared for assonance |
| `stanza_rhyme_pattern` | the stanza's rhyme scheme, e.g. `abba` |
| `stanza_expected_pattern` | the scheme of the chosen stanza type |
| `stanza_type`, `stanza_subtype` | stanza type and subtype, also with their `_score` field |
| `poem_type`, `poem_subtype` | poem type and subtype, also with their `_score` field |

Two minor columns, not evaluated:

| Column | Content |
|---|---|
| `refrain` | `True` when the line's text (ignoring case and punctuation) occurs more than once in the poem; used only to detect the `cosaute` poem type |
| `verse_type` | experimental: small subset of verse-line types defined by stress positions, when the stresses match exactly (Gama detects a full inventory of line types, independent of Gators) |

How the stanza and poem types are scored, and how to add or change a type, is
described in [`docs/STANZA_AND_POEM_TYPES.md`](docs/STANZA_AND_POEM_TYPES.md).

### Python

```python
from gators_verse import analyze

poem = """Aquel romor de cántigas e risas,
Ir, vir, algarear;
Aquel falar de cousas que pasaron
Y outras que pasarán;
Aquela, en fin, vitalidade inquieta
Xuvenil, tanto mal
Me fixo, que lles dixen:
Ivos e non volvás."""

results, stanza_scores, poem_scores = analyze(poem)
results[["rhyme", "stanza_type"]]   # - a - a - a - a, silva_arromanzada
```

`analyze()` does what the `gators-verse` command does: it takes a plain-text poem or a
DataFrame with the columns above, and uses Gama, when `gama-verse` is installed,
for spelling normalization and meter (`use_gama=False` turns this off). Its two
last steps, `transcribe()` and `annotate()`, can also be called on their own,
for input that already has its transcription.

## Evaluation

Gators was evaluated on these annotated poems:

- the rhyme corpus (`evaluation/test_corpus.tsv`), developed from openly
  licensed sources: the 2,065 lines of Gama's scansion development corpus
  plus an extra 123-line poem (Rosalía de Castro, "Alborada"), 33 poems and
  2,188 lines in all. We call it the open set below. It has gold rhyme, and
  255 stanzas with a gold stanza type, covering 18 stanza types, but only 11
  with five or more stanzas;
- poems from a corpus of Galician poetry based on the TILG corpus (about
  155,000 lines, 1777-1908), in `evaluation/tilg/`: TILG sample, TILG
  targeted and TILG rare (117 poems, 445 stanzas with a gold stanza type,
  covering 45 stanza types), and TILG sonnets (65 poems of sonnet length,
  to evaluate the sonnet). The source corpus cannot be redistributed as a
  whole, but these poems are published with permission from its holders.

Together they cover 46 of the 52 stanza types. The other 6 are rare: in the
whole corpus, Gators assigns them to 4 of 18,421 stanzas (0.02%).

| End to end (Gama normalization and meter) | Rhyme F1, all pairs | Rhyme F1, mean per poem | Stanza type accuracy |
|---|---|---|---|
| Open set | 98.24% | 96.89% | 97.25% |
| TILG sample (corpus estimate) | not evaluated | not evaluated | 88.2%* |

\* Estimated for the whole corpus from TILG sample, 61 of the 117 poems. The
gold labels are those first annotated, except for 27 stanzas on which two
annotators disagreed, which were adjudicated. Version 1.0.0, released before
TILG sample was annotated, scores 86.1% on the labels as first annotated. The
later versions were developed mainly on the other 56 poems (TILG targeted
and TILG rare), chosen to cover stanza types missing from TILG sample, but
some of their rules address errors first seen in TILG sample, so 88.2% is
not an independent estimate.

Without Gama and without meter in the input, stanza type accuracy on the
open set falls to 32.94% (rhyme F1 94.30%).

`evaluation/run_all.sh` reproduces all these figures. See
[`docs/EVALUATION.md`](docs/EVALUATION.md) for the metrics, the settings,
and how the TILG poems were chosen and scored, and
[`iaa/README.md`](iaa/README.md) for the agreement between the two rhyme
annotators (pairwise F1 0.972 over all pairs, 0.935 per poem, on the 30 poems
both annotated).

## Tests

```bash
pip install ".[test]"
pytest
```

## Citation

Anxo Alonso Pérez and Pablo Ruiz Fabo (2026). Gators: Galician Tool for Rhyme and Stanza. CiTIUS, Universidade de Santiago de Compostela. https://doi.org/10.5281/zenodo.24443054

## License

Gators is licensed under GPLv3; see [LICENSE](LICENSE). The evaluation data
(`evaluation/test_corpus.tsv` and `evaluation/tilg/`) are licensed under
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/); for
the provenance of the TILG data, see
[`evaluation/tilg/README.md`](evaluation/tilg/README.md). Of the texts of the
open set, 22 of the 33 poems (1,686 of the 2,188 lines) come from Galiciana,
Biblioteca Dixital de Galicia: from the editions in its collection *Clásicos
da literatura galega* (CC BY 4.0) of Rosalía de Castro, *Cantares gallegos*
(1863) and *Follas novas* (1880); Manuel Curros Enríquez, *O divino sainete*
(1888); Valentín Lamas Carvajal, *Saudades gallegas* (1880); and Eduardo
Pondal, *Queixumes dos pinos* (1886); and from its public-domain ebook of
Manuel Curros Enríquez, *Aires d'a miña terra* (2nd ed., 1881). The
`digitalSource` column of `evaluation/test_corpus.tsv` gives the source of
some of the others.
