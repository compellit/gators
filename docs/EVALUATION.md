# Evaluation

`evaluation/evaluate.py` evaluates the rhyme letters and stanza types that
Gators assigns, against the gold annotation of the open set
(`evaluation/test_corpus.tsv`, 33 poems, 2,188 lines; see the
[README](../README.md#evaluation)). Rhyme detection is
evaluated as a set of relationships between lines rather than by comparing the
letter assigned to each line literally.

`evaluation/run_all.sh` reruns the whole evaluation; see
[Running the evaluation](#running-the-evaluation).

Stanza types were also evaluated on four sets of poems from a corpus of
Galician poetry based on the TILG corpus (TILG sample, TILG targeted, TILG
rare and TILG sonnets), published in `evaluation/tilg/`; see [Corpus
evaluation](#corpus-evaluation). The figures are
for version 1.3.1.

## Why rhyme is evaluated pairwise

Rhyme letters are arbitrary within a poem. For example, `abab` and `cdcd`
describe the same rhyme structure even though none of their letters match. The
evaluator therefore converts every rhyme chain into all the pairs of lines
belonging to that chain.

For example, the chain `aaaa` contains six rhyme pairs:

```text
1-2  1-3  1-4  2-3  2-4  3-4
```

Pairs are created only within the same poem. A pair is:

- a true positive (`tp`) when it appears in both prediction and gold;
- a false positive (`fp`) when it appears only in the prediction;
- a false negative (`fn`) when it appears only in gold.

Pairs absent from both are not counted, so there are no true negatives.

Unrhymed lines never form a pair: Gators marks them `-`, and the gold
annotation `0`; an empty cell counts as unrhymed too. Letters are compared
ignoring case, so `A` and `a` are the same rhyme.

## Rhyme metrics

```text
precision = tp / (tp + fp)
recall    = tp / (tp + fn)
f1        = 2 * precision * recall / (precision + recall)
```

Pairwise F1 is the main rhyme result, with precision and recall showing
whether errors come mainly from extra or missed rhymes. None of these needs
true negatives.

A rhyme chain of n lines gives n(n-1)/2 pairs, so the F1 over all pairs is
dominated by the poems with long chains (in the open set, three of the 33
poems have 61% of the pairs, one of them 39%). The F1 is therefore also
computed per poem and averaged over the poems (`macro_f1`), each poem counting
the same:

```text
poem_f1  = 2 * tp / (2 * tp + fp + fn)     (the pairs of one poem)
macro_f1 = mean of poem_f1 over the poems with at least one counted pair
```

Metrics that need true negatives (accuracy, specificity, Cohen's kappa) are
not reported. True negatives would be all the remaining pairs of lines within
a poem, and they would swamp the rest; accuracy would be disproportionately high.

## Stanza evaluation

Lines are grouped by poem and stanza. The first gold stanza type in each stanza
is compared with the first predicted `stanza_type` and `stanza_subtype`. A
stanza is correct when the gold type exactly equals either of them. A stanza
with no predicted type stays in the denominator and counts as wrong
(`stanzas_without_prediction`).

Stanzas whose type in the gold column is `none` or empty are not evaluated. In the open
set, `none` means that the stanza is not part of the gold annotation, not
that it should get no stanza type. Of the 368 stanzas in the open set, 255 have
a gold type and 113 have "none".

```text
stanza_accuracy = stanzas_correct / stanzas
```

This is exact label accuracy. The pattern, meter and other similarity scores
that Gators computes do not contribute to it.

## Running the evaluation

`evaluation/run_all.sh` reruns the evaluation on the open set and on
the TILG sets, and prints all the figures of this document. It needs
`gators-verse` installed with the `gama` extra, and `gama-verse`'s data files,
and takes about 20 minutes:

```bash
evaluation/run_all.sh
```

On the open set, it runs three steps:

1. `prepare.py` writes the open set as Gators input, with the
   standard column names, to `evaluation/results/input/`. The gold meter
   (`nbSyll`, `meterNbr`) goes into `metrical_syllables` and
   `stressed_syllables`; the gold rhyme letters and stanza types go into
   `gold_rhyme` and `gold_stanza_type`. The corpus's `nbSG`, `gprMet` and
   `gprMetNoA` columns are an earlier Gama output and are not used.
2. `gators-verse` annotates the corpus in three settings.
3. `evaluate.py` scores each setting.

| Setting | Spelling normalization | meter |
|---|---|---|
| `gold_meter` | Gama | gold annotation |
| `end_to_end` | Gama | Gama |
| `no_gama` | none (light cleanup only) | none |

The gold meter is the manually corrected scansion of the poems, made for
evaluating Gama. Poem 34 (Rosalía de Castro's "Alborada", with lines split
inside words) is not part of it and has no gold meter, so in `gold_meter` its
lines get no meter; its stanzas have no gold type, so this only affects rhyme.

`gold_meter` evaluates the rhyme and stanza analysis on its own; `end_to_end`
is what a user gets with `gators-verse[gama]`, and `no_gama` what a user gets
with the base install and no meter in the input.

It then runs `evaluation/tilg/run_tilg.sh`, which evaluates Gators end to end
on the TILG sets ([Corpus evaluation](#corpus-evaluation)): TILG sample,
TILG targeted, TILG rare, TILG sonnets, and version 1.0.0 on the TILG sample, for the
held-out figure (this step checks out the git tag `v1.0.0` in a temporary
worktree, and is skipped outside a git clone). Finally,
`evaluation/figures.py` prints the figures from the summary files. The data,
scripts and output files of the TILG sets are described in
[`evaluation/tilg/README.md`](../evaluation/tilg/README.md).

To evaluate a single results file:

```bash
python evaluation/evaluate.py RESULTS.tsv OUTPUT_DIR
```

The results file must have the columns `poem_id`, `stanza_n`, `line_id`,
`text`, `rhyme`, `gold_rhyme`, `stanza_type`, `stanza_subtype`,
`gold_stanza_type`, `stanza_rhyme_pattern` and `stanza_expected_pattern`, as
written by Gators from `prepare.py`'s input.

## Output files

Each setting's folder in `evaluation/results/` has:

- `results.tsv`: the output of Gators.
- `pairs.tsv`: one row for every pair present in prediction, gold, or both:
  - `line_pair`: identifiers of the two lines;
  - `pred_pair` and `gold_pair`: their labels;
  - `pred_same` and `gold_same`: whether each annotation links the lines;
  - `correct`: whether the two pairwise decisions agree.
- `poems.tsv`: rhyme per poem: the pair counts (`tp`, `fp`, `fn`) and the
  poem's F1, for the poems with at least one counted pair.
- `stanzas.tsv`: one row per evaluated stanza, with the gold and predicted
  types, whether the prediction is correct, and the observed and expected rhyme
  patterns.
- `summary.tsv`: the metrics above (including `macro_f1`), with the counts of
  poems, lines, pairs and stanzas.

## Results on the open set

| Setting | Rhyme F1, all pairs | Rhyme F1, mean per poem | Stanza type accuracy |
|---|---|---|---|
| `gold_meter` | 98.24% | 96.87% | 97.25% (248 of 255) |
| `end_to_end` | 98.24% | 96.89% | 97.25% (248 of 255) |
| `no_gama` | 94.30% | 91.97% | 32.94% (84 of 255) |

The open set covers 18 stanza types, but only 11 with five or more
stanzas.

## Corpus evaluation

### The corpus

The corpus has about 155,000 lines of poetry in Galician (4,736 poems by 108
authors, 1777-1908), most of it from the TILG corpus of the Instituto da
Lingua Galega. It cannot be redistributed as a whole, but the poems annotated
for this evaluation are published in `evaluation/tilg/`, under CC BY-NC-SA
4.0 (see its README for provenance and permission). An earlier version of
Gators had tagged the whole corpus with stanza types and scores, which were
used to choose the test poems; the results below are from the current
version.

### TILG sample

Sampling unit: whole poems of 4 to 80 lines, entirely in Galician, with less
than 30% of their lines in the open set. Each poem was put in a
confidence bin by the mean score of its stanzas:

| Bin | Mean stanza type score | Poems | Annotated stanzas | Share of sample stanzas | Share of eligible corpus stanzas\* |
|---|---|---|---|---|---|
| low confidence | below 0.75 | 26 | 122 | 41% | 15% |
| mid confidence | 0.75 to 0.95 | 20 | 126 | 43% | 23% |
| high confidence | 0.95 and above | 15 | 48 | 16% | 62% |

\* Eligible corpus stanzas: the stanzas of all the corpus poems that meet the
sampling filters above (4 to 80 lines, entirely in Galician, less than 30% of
their lines in the open set) and have a stanza type score.

The low and mid bins have a larger share of the sample than of the corpus, on
purpose: high-confidence poems are mostly correct and say little about errors. Within a bin, poems were
taken in turns over their most frequent predicted stanza type, so that
frequent, easy types (`cantar`, `romance`) did not take up the sample, and
there were at most two poems per author.

The 61 poems cover 32 stanza types. Each stanza was annotated with its stanza
type, or `no_type` when no type in Gators' inventory fits it.

### TILG targeted

Sampling by confidence left out some types that are frequent in the corpus. We
added 12 poems (TILG targeted) for six of them (`romance_arte_maior`, `seguidilla_real`,
`soledad`, `seguidilla`, `copla_real`, `sexta_rima`), chosen among the poems
Gators assigns these types to, with the same filters and at most one poem per
author for each type. Gators finds `sexta_rima` only in poems longer than 80
lines, so the first 13 stanzas of one such poem were used.

These poems were chosen by hand, so they are not a sample of the corpus: they
show how Gators handles these types, and are left out of the corpus estimate.
They were also used to develop version 1.2.0: its new rules were checked
against them.

### TILG rare

After TILG sample and TILG targeted, 12 stanza types still had no
annotated stanza. We added 44 poems (TILG rare, 89 annotated stanzas): every corpus poem
where an earlier version of Gators had predicted one of seven of these types
(`seguidilla_xitana`, `copla_arte_menor`, `cuarteta_asonantada`,
`copla_arte_maior`, `ovillejo`, `endecha_real`, `seguidilla_chamberga`),
without score, length or author filters, and the poems where Gators found a
`décima_antiga`. Long poems were cut to the stanzas around the rare ones.
They were annotated without seeing Gators' predictions.

These poems were used to develop version 1.2.0: its new rules were checked
against them, and the minimum score of 0.4 (see [Results](#results)) was
chosen on them. Their results are therefore not an independent estimate, and
they are left out of the corpus estimate.

### Annotation

The annotator saw Gators' prediction for each stanza and confirmed or
corrected it. As a preliminary test for anchoring (whether seeing the
prediction biases the annotation), 12 of the TILG sample poems (5, 4 and 3 per
bin) were annotated without it. On these, accuracy is 76.4% (55 of 72
stanzas), against 83.0% on the others (186 of 224). However, with only 12
poems, the blind sample is still too small to tell anchoring apart from these
poems' difficulty.

### Gold labels

A second annotator labeled 117 stanzas of TILG sample (26 poems) without
seeing the first annotation or Gators' predictions. Cohen's kappa was 0.75
(76.9% agreement); most disagreements were stanzas that one annotator left
as `no_type`. The 27 disagreements were adjudicated. The same annotator also
labeled 20 poems of TILG sonnets as sonnet or not, agreeing on all 20. The
second annotation is `evaluation/tilg/second_annotation.tsv`, scored by
`evaluation/tilg/evaluate_agreement.py`.

The gold labels are those first annotated, except for these 27 adjudicated
stanzas; this applies to TILG sample, TILG targeted and TILG rare.
The accuracy figures below do not use the labels revised during the analysis
of Gators' errors, since they could overestimate system quality: almost all
of them were changed to Gators' prediction. Types added
to the inventory during the evaluation (`silva`, `oitava_lira`) therefore
have few gold stanzas: stanzas annotated before they existed keep their
first label, usually `no_type`.

### Scoring

Gators was run end to end (Gama normalization and meter). Scoring follows
[Stanza evaluation](#stanza-evaluation), with three differences:

- Stanzas of a single line are not evaluated.
- A stanza annotated `no_type` is correct only when Gators gives it no type.
  Gators gives the best-scoring type whenever any type is a candidate, so
  stanzas annotated `no_type` are often system errors. Gators gives no type
  only when the hard limits of every type (meter floors, minimum lengths) rule
  the stanza out, or when a minimum score is required and no type reaches it.
- Besides what follows from the application of hard constraints, with a
  minimum score, a type or subtype scoring below it is not output, and a
  stanza left without a type is predicted `no_type`.

### Corpus estimate

Accuracy on TILG sample is lower than on the corpus as a whole, because the
low and mid bins are over-represented. The estimate weights each bin's
accuracy by that bin's share of the eligible corpus stanzas (the table
above):

```text
estimate = 0.15 * accuracy_low + 0.23 * accuracy_mid + 0.62 * accuracy_high
```

The exact weights are 1,277, 2,038 and 5,400 of the 8,715 eligible corpus
stanzas.

### Results

| Stanza type accuracy | All types | Min. score 0.4 | Min. score 0.75 |
|---|---|---|---|
| **Open set** (255 stanzas) | 97.3% (248) | 97.3% (248) | 93.7% (239) |
| **TILG sample**, all (296 stanzas) | 81.4% (241) | 82.8% (245) | 70.6% (209) |
| ↳ low confidence (122 stanzas) | 77.9% (95) | 81.1% (99) | 58.2% (71) |
| ↳ mid confidence (126 stanzas) | 80.2% (101) | 80.2% (101) | 73.8% (93) |
| ↳ high confidence (48 stanzas) | 93.8% (45) | 93.8% (45) | 93.8% (45) |
| **Corpus estimate**\*\* | **88.2%** | **88.7%** | **83.9%** |
| **TILG targeted** (60 stanzas)\* | 90.0% (54) | 90.0% (54) | 85.0% (51) |
| **TILG rare** (89 stanzas)\* | 67.4% (60) | 70.8% (63) | 57.3% (51) |

\* Used for development; see [TILG targeted](#tilg-targeted) and
[TILG rare](#tilg-rare). The minimum score of 0.4 was chosen on
TILG rare.

\*\* Version 1.0.0, released before TILG sample was annotated, scores 86.1%
(84.1% at 0.75) on the labels as first annotated. The later versions were
developed mainly on TILG targeted and TILG rare, but some of their
rules address errors first seen in TILG sample (the types `silva` and
`oitava_lira` came from its error analysis), so the estimate for version
1.3.1 is not independent.

The figures in parentheses are numbers of correct stanzas. The bins are
small, so a few stanzas move their accuracy by several points: one stanza is
0.8 points in the low and mid bins and 2.1 points in the high bin. Stanzas of
the same poem tend to be right or wrong together.

The open set is scored here with the corpus rules; it has no `no_type`
stanzas, so only the minimum score changes its result.

A minimum score of 0.4 turns some low-scoring errors into correct `no_type`
predictions (4 in TILG sample, 3 in TILG rare) and drops no correct
type in any of these sets, so accuracy goes up a little.
At 0.75 it drops many more correct types, so accuracy goes down. To keep only
the more reliable types, filter the output on `stanza_type_score` at 0.4.

In TILG targeted, Gators gets 54 of 60 stanzas right, among them 13
`seguidilla`, 9 `soledad`, 7 `sexta_rima`, 6 `seguidilla_real` and 9
`romance_arte_maior`. Two of the `romance_arte_maior` stanzas have two lines
each; they are typed as part of the romance (see [Stanza and poem
types](STANZA_AND_POEM_TYPES.md#short-blocks-of-a-romance)). The 6 errors
are one poem of hendecasyllabic quatrains with the same ó-o assonance in the
even lines throughout, annotated `no_type`, which Gators types as
`romance_arte_maior` (a romance laid out in quatrains).

### Coverage

Together, the open set, TILG sample, TILG targeted and TILG rare cover 46
of the 52 stanza types (33 with five or more
stanzas). The other 6 are rare in the corpus. These are the numbers of corpus
stanzas that the current version of Gators assigns them to, run over the
whole corpus (not gold counts: stanzas of these types that Gators misses are
not counted):

| Stanza type | Corpus stanzas |
|---|---|
| `endecha_real` | 3 |
| `cuaderna_vía` | 1 |
| `copla_mixta`, `estrofa_alcaica`, `seguidilla_chamberga`, `terceto_monorrimo` | 0 |

In all, 4 of the 18,421 stanzas in the corpus (0.02%).

Of the 10 poem types, only the sonnet (`soneto`) is evaluated as a poem (see
[Results per type](#results-per-type)). Five are evaluated through the stanza
type each is built on: `romance`, `romancillo`, `romance_arte_maior`, `silva`
and `silva_arromanzada`.
`soneto_con_estrambote`, `haiku` and `cosaute` are not evaluated because we
found no examples in the corpus. We found no `sonetillo` either: none of the
corpus's 23 poems of 14 lines in lines of 8 syllables or fewer has a sonnet
rhyme scheme.

### Results per type

Results for each stanza type on TILG sample (296 stanzas), with version
1.3.1, the gold labels described in [Gold labels](#gold-labels) and no minimum
score. The figures are numbers of stanzas, not weighted by bin. Precision is
the share of the stanzas Gators assigns a type to that are correct; recall is
the share of the stanzas annotated with a type that Gators gets correct.

| Type | Gold | Predicted | Correct | Precision | Recall | F1 |
|---|---|---|---|---|---|---|
| `cantar` | 5 | 4 | 4 | 100.0% | 80.0% | 88.9% |
| `copla_castelá` | 1 | 1 | 1 | 100.0% | 100.0% | 100.0% |
| `copla_de_pé_quebrado` | 0 | 4 | 0 | 0.0% | – | – |
| `cuarteta` | 7 | 7 | 7 | 100.0% | 100.0% | 100.0% |
| `cuarteto` | 7 | 7 | 7 | 100.0% | 100.0% | 100.0% |
| `cuarteto_lira` | 6 | 7 | 6 | 85.7% | 100.0% | 92.3% |
| `décima_antiga` | 0 | 1 | 0 | 0.0% | – | – |
| `espinela` | 7 | 7 | 7 | 100.0% | 100.0% | 100.0% |
| `estrofa_francisco_de_la_torre` | 1 | 3 | 1 | 33.3% | 100.0% | 50.0% |
| `estrofa_sáfica` | 8 | 5 | 4 | 80.0% | 50.0% | 61.5% |
| `lira` | 4 | 1 | 1 | 100.0% | 25.0% | 40.0% |
| `novena` | 3 | 3 | 3 | 100.0% | 100.0% | 100.0% |
| `octavilla` | 17 | 18 | 17 | 94.4% | 100.0% | 97.1% |
| `oitava` | 14 | 14 | 14 | 100.0% | 100.0% | 100.0% |
| `oitava_lira` | 1 | 2 | 1 | 50.0% | 100.0% | 66.7% |
| `oitava_real` | 4 | 4 | 4 | 100.0% | 100.0% | 100.0% |
| `pareado` | 5 | 5 | 5 | 100.0% | 100.0% | 100.0% |
| `quinteto` | 2 | 4 | 2 | 50.0% | 100.0% | 66.7% |
| `quintilla` | 11 | 10 | 10 | 100.0% | 90.9% | 95.2% |
| `redondilla` | 23 | 23 | 23 | 100.0% | 100.0% | 100.0% |
| `romance` | 12 | 12 | 9 | 75.0% | 75.0% | 75.0% |
| `romance_arte_maior` | 0 | 12 | 0 | 0.0% | – | – |
| `romancillo` | 9 | 10 | 9 | 90.0% | 100.0% | 94.7% |
| `seguidilla_composta`† | 7 | 6 | 6 | 100.0% | 85.7% | 92.3% |
| `serventesio` | 64 | 54 | 53 | 98.1% | 82.8% | 89.8% |
| `sétima` | 2 | 3 | 2 | 66.7% | 100.0% | 80.0% |
| `sétima_lira` | 2 | 1 | 1 | 100.0% | 50.0% | 66.7% |
| `setina` | 5 | 6 | 5 | 83.3% | 100.0% | 90.9% |
| `sexteto` | 7 | 16 | 6 | 37.5% | 85.7% | 52.2% |
| `sexteto_lira` | 11 | 2 | 1 | 50.0% | 9.1% | 15.4% |
| `sextilla` | 5 | 6 | 5 | 83.3% | 100.0% | 90.9% |
| `silva` | 2 | 4 | 1 | 25.0% | 50.0% | 33.3% |
| `silva_arromanzada` | 1 | 4 | 1 | 25.0% | 100.0% | 40.0% |
| `soneto`\* | 40 | 37 | 37 | 100.0% | 92.5% | 96.1% |
| `tercerilla` | 9 | 8 | 8 | 100.0% | 88.9% | 94.1% |
| `terceto` | 8 | 10 | 8 | 80.0% | 100.0% | 88.9% |
| `no_type` | 26 | 12 | 9 | 75.0% | 34.6% | 47.4% |

\* Poem type, counted in poems (inner stanza types not evaluated here), on TILG
sonnets: 60 corpus poems of sonnet length whose stanzas are not used
elsewhere in the evaluation.

† The only seguidilla variant in TILG sample. `seguidilla` and
`seguidilla_real` are in TILG targeted, `seguidilla_xitana` in TILG rare.

As in the rest of the evaluation, a stanza is correct when its gold label is
either the type or the subtype Gators assigns. A correct prediction is counted
under the label that matches the gold, and a wrong one under the most specific
label Gators assigns: a stanza annotated `oitava` and typed `oitava` with the
subtype `oitava_lira` counts as a correct `oitava` prediction. Most types have
few stanzas in TILG sample, so one stanza can move their figures by many
points.

Of the 56 errors, 24 are stanzas annotated `no_type`. Single poems account
for most of the errors of two types: 9 of the 11 missed `serventesio` stanzas
are one poem, typed `romance_arte_maior`, and all 11 `sexteto_lira` stanzas
are one poem, 10 of them typed `sexteto` without the subtype.

## Comparing systems

For a strictly controlled comparison, use the same lines, poem boundaries and
gold rhyme relationships for every system. Different test corpora can still
use the same method, but their scores should not be interpreted as a direct
head-to-head comparison.
