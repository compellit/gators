# TILG test sets

Poems of 19th-century Galician poetry annotated with stanza types (and, for
TILG sonnets, poem types), used to evaluate Gators beyond the open set
(`../test_corpus.tsv`): TILG sample, TILG targeted and TILG rare (stanza
types) and TILG sonnets (the sonnet as a poem type). How the poems were chosen, annotated and
scored, and the results, are in [docs/EVALUATION.md](../../docs/EVALUATION.md#corpus-evaluation).

## Provenance

The texts come from a corpus of Galician poetry of 1777-1908 (about 155,000
lines), most of it from the TILG corpus (Tesouro Informatizado da Lingua
Galega) of the Instituto da Lingua Galega (ILG), Universidade de Santiago de
Compostela. All the poems of `stanzas.tsv` and 59 of the 65 poems of
`sonnets.tsv` are from TILG works; the other 6 sonnets are from public
sources (`source_kind` in `sonnets_info.tsv`). The ILG gave permission in
2026 to publish the TILG lines of TILG sample, targeted and rare. The
`source` column gives each poem's identifier in the corpus.

The annotations (stanza types, poem types and the poem metadata in the
`*_info.tsv` files) were made for the evaluation of Gators.

## License

These data files are licensed under the [Creative Commons
Attribution-NonCommercial-ShareAlike 4.0 International
license](https://creativecommons.org/licenses/by-nc-sa/4.0/) (CC BY-NC-SA
4.0): `stanzas.tsv`, `stanzas_info.tsv`, `adjudicated_stanzas.tsv`,
`sonnets.tsv`, `sonnets_info.tsv`, `second_annotation.tsv`, and the files
in `results/` that contain their text. The scripts are under the license of
the repository (GPLv3). The open set (`../test_corpus.tsv`) is also licensed
under CC BY-NC-SA 4.0.

## Files

| File | Content |
|---|---|
| `stanzas.tsv` | TILG sample, targeted and rare, one row per line (2,812 lines, 117 poems) |
| `stanzas_info.tsv` | One row per poem of `stanzas.tsv`: set, confidence bin, whether it was annotated blind |
| `adjudicated_stanzas.tsv` | The 27 stanzas adjudicated after the inter-annotator study: label as first annotated and adjudicated label |
| `sonnets.tsv` | TILG sonnets, one row per line (946 lines, 65 poems) |
| `sonnets_info.tsv` | One row per poem of `sonnets.tsv` |
| `second_annotation.tsv` | The second, independent annotation: 117 stanzas of 26 poems of TILG sample (`task` `stanza`) and 20 poems of TILG sonnets (`task` `poem`) |
| `run_tilg.sh` | Runs Gators on the sets and scores it |
| `evaluate_stanzas.py` | Stanza type accuracy per set, corpus estimate, results per type, coverage |
| `evaluate_sonnets.py` | Poem-level evaluation of the sonnet |
| `evaluate_agreement.py` | Agreement between the two annotations (Cohen's kappa) |
| `results/` | Inputs, Gators' output and scores (see [Results](#results)) |

The tables keep the columns they were annotated with. The ones used in the
evaluation are:

- `lineID`, `workId` (poem), `stanzaNbr` (stanza in the poem), `lines` (the
  text of the line);
- `stanzaTypeNarrow`: the gold stanza type of the line's stanza, or
  `no_type` when no type in Gators' inventory fits it; `none` or empty for
  stanzas that are not evaluated;
- `stanzaTypeBroad` (`sonnets.tsv`): the gold poem type (`soneto`,
  `soneto_con_estrambote` or `no_type`);
- `source`: the poem's identifier in the corpus; `comment`: annotator notes.

The other columns are left from the annotation tables and are not used:
`pred_stanza_type` and `pred_stanza_score` are the prediction of an earlier
version of Gators, shown to the annotator in the pre-annotated poems;
`gumperLine`, `nbSG` and `gprMet` are an earlier Gama output (text, syllable
count and stresses); the other meter columns, `rhyme` and a few others are
empty. In `second_annotation.tsv`, `task` says whether the
poem was labeled stanza by stanza (`stanza`, in `stanzaTypeNarrow`) or as a
whole (`poem`, in `stanzaTypeBroad`), and `gators_rhyme` holds Gators' rhyme
letters, shown to the annotator as a help (its stanza types were not shown).

In `stanzas_info.tsv`, `bin` gives the set: `low`, `mid` and `high` are the
confidence bins of TILG sample (workIds 101-161), `targeted` is TILG
targeted (201-212) and `rare` TILG rare (301-344). `blind` is `True` for the
TILG sample poems annotated without seeing Gators' prediction; TILG targeted
was pre-annotated and TILG rare annotated blind. `score`, `pred_type` and `pred_stanzas` are the earlier version's
scores and types the sample was drawn with. TILG sonnets are workIds 401-465.

## Gold labels

`stanzas.tsv` holds the gold used for every figure: the labels as first
annotated, except for the 27 stanzas of TILG sample adjudicated after a
second annotation (see [Gold labels](../../docs/EVALUATION.md#gold-labels)).
`adjudicated_stanzas.tsv` lists these stanzas with both labels; 19 of them
changed. The labels as first annotated are needed only for the held-out
figure of version 1.0.0.

## Running

```bash
evaluation/tilg/run_tilg.sh
```

It needs `gators-verse` installed with the `gama` extra, and `gama-verse`'s
data files, and takes about 10 minutes. `evaluation/run_all.sh` runs it after
the open set, and prints all the figures. The held-out run checks
out version 1.0.0 (git tag `v1.0.0`) in a temporary git worktree; outside a
git clone it is skipped.

## Results

`results/stanzas/` (current version), `results/held_out/` (version 1.0.0 on
the labels as first annotated) and `results/sonnets/` each have:

- `input/input_no_meter.tsv` (not in `held_out/`, which uses the input in
  `stanzas/`): the Gators input, written by `../prepare.py`;
- `results.tsv`: the output of Gators, end to end (Gama normalization and
  meter);
- `summary.tsv`: stanzas, correct stanzas and accuracy per set and minimum
  score, with the corpus estimate (`poems.tsv` and `summary.tsv` for the
  sonnets);
- `stanzas.tsv`: one row per scored stanza;
- `per_type.tsv`: results per stanza type on TILG sample;
- `coverage.tsv` (`results/stanzas/` only): gold stanzas per stanza type over
  the open set and TILG sample, targeted and rare.

`results/agreement/` has `stanzas.tsv` and `sonnets.tsv` (both annotators'
labels per stanza or poem) and `summary.tsv` (agreement, Cohen's kappa and
its 95% bootstrap interval over poems).
