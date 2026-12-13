# Stanza and poem types

Gators assigns a stanza type to each stanza and a poem type to each poem
by scoring them against the entries of two files:

- `src/gators_verse/data/stanza_patterns.json` (52 stanza types; the
  `ovillejo` has three entries and the `estrofa_manriqueña` two, for 55
  entries in total)
- `src/gators_verse/data/poem_patterns.json` (10 poem types)

Each entry describes one type: its rhyme scheme, meter, rhyme type, and, for
poems, the stanza types and counts it expects. Every entry gets a score
between 0 and 1, and the best one is chosen. The score is an average of
similarities, not a probability: the scores of competing types do not add up
to 1, and they are not calibrated.

To add a type or change one, edit these files; no code changes are needed.

## Types

The tables summarize the entries; the files are the reference. "Syllables"
reads as in [Meter](#meter): "up to 8" is `meter_kind: "max"`, "9 or more"
`"min"`, "7 and 11" `"mixed"`, and "7-5-7-5" gives the count of each line.
A scheme marked "any" is not scored.

The Relation column describes how Gators decides which type to output, not
necessarily how the stanzas are related historically or poetically.
"Refines X" means that when X wins and this type also fits the stanza, this
type is output instead of X. "Subtype of X" means that the stanza is output
with X as its type and this one as its subtype. For example,
`copla_de_pé_quebrado` refines `sextilla` only because a 6-line copla de pé
quebrado also fits the sextilla, which accepts any rhyme scheme, and would
otherwise be output as one. See [Subtypes and refinements](#subtypes-and-refinements).

The definitions are based on Domínguez Caparrós (2014), Paraíso (2000),
Rodríguez Fer (1991) and Jauralde Pou (2020); see [References](#references).
The `sources` and `notes` of an entry give the pages or sections it follows,
and which work was preferred where they disagree.


### Stanza types

| Stanza type | Lines | Syllables | Rhyme scheme | Rhyme | Relation |
|---|---|---|---|---|---|
| `pareado` | 2 | 3 to 20 | `aa` | either |  |
| `tercerilla` | 3 | up to 8 | `a-a` | consonant |  |
| `terceto` | 3 | 9 or more | `-aa`, `a-a`, `aa-` | consonant |  |
| `soledad` | 3 | up to 8 | `a-a` | assonant |  |
| `terceto_monorrimo` | 3 | 9 or more | `aaa` | consonant | refines `terceto` |
| `cantar` | 4 | up to 8 | `-a-a` | either | refines `romance`, `romancillo` |
| `cuaderna_vía` | 4 | 14 | `aaaa` | consonant |  |
| `cuarteta` | 4 | up to 8 | `abab` | consonant | refines `cantar` |
| `cuarteta_asonantada` | 4 | up to 8 | `abab` | assonant | refines `romance`, `romancillo` |
| `cuarteto` | 4 | 9 or more | `abba` | consonant |  |
| `cuarteto_lira` | 4 | 7 and 11 | `abab`, `abba`, `-a-a` | either |  |
| `estrofa_francisco_de_la_torre` | 4 | 11-11-11-7 | `----` | any | subtype of `cuarteto_lira` |
| `estrofa_sáfica` | 4 | 11-11-11-5 | `----` | any | subtype of `cuarteto_lira` |
| `estrofa_alcaica` | 4 | 10-10-9-10 | `0000` | any | subtype of `cuarteto_lira` |
| `endecha_real` | 4 | 7-7-7-11 | `-a-a` | assonant | refines `cuarteto_lira` |
| `redondilla` | 4 | up to 8 | `abba` | either |  |
| `seguidilla` | 4 | 7-5-7-5 | `-a-a` | either | subtype of `cantar` |
| `seguidilla_real` | 4 | 10-6-10-6 | `-a-a` | either |  |
| `seguidilla_xitana` | 4 | 6-6-11-6 | `-a-a` | assonant |  |
| `serventesio` | 4 | 9 or more | `abab` | consonant |  |
| `lira` | 5 | 7 and 11, at least two of each | `ababb`, `abaab`, `ababa` | consonant |  |
| `quinteto` | 5 | 9 or more | 5 schemes, e.g. `aabab` | consonant |  |
| `quintilla` | 5 | up to 8 | 5 schemes, e.g. `aabab` | consonant |  |
| `sexteto` | 6 | 9 or more | any | consonant |  |
| `sexta_rima` | 6 | 11 | `aabcbc`, `aabccb`, `ababcc` | consonant | subtype of `sexteto` |
| `sexteto_lira` | 6 | 7 and 11 | any | consonant | subtype of `sexteto` |
| `sextilla` | 6 | up to 8 | any | consonant |  |
| `copla_de_pé_quebrado` | 3 or more | 8 and 4 | free; every line should rhyme (`1` repeated), some may not | consonant | refines `octavilla`, `sextilla` |
| `estrofa_manriqueña` | 6 or 12 | 8-8-4-8-8-4, twice in 12 lines | `abcabc`, `abcabcdefdef` | consonant | subtype of `copla_de_pé_quebrado` |
| `copla_mixta` | 7 | up to 8 | `abbacca` | consonant |  |
| `seguidilla_composta` | 7 | 7-5-7-5-5-7-5 | `-a-ab-b` | either | subtype of `setina` |
| `sétima` | 7 | 9 or more | any | any |  |
| `sétima_lira` | 7 | 7 and 11 | any | consonant | subtype of `sétima` |
| `setina` | 7 | up to 8 | any | any |  |
| `copla_arte_maior` | 8 | 9 or more | 8 schemes, e.g. `ababbaab` | consonant | subtype of `oitava` |
| `copla_arte_menor` | 8 | up to 8 | 24 schemes, e.g. `abababab` | consonant | subtype of `octavilla` |
| `copla_castelá` | 8 | 8 | 4 schemes, e.g. `ababcdcd` | consonant | subtype of `octavilla` |
| `octavilla` | 8 | up to 8 | any | either |  |
| `oitava` | 8 | 9 or more | any | any |  |
| `oitava_lira` | 8 | 7 and 11 | any | consonant | subtype of `oitava` |
| `oitava_real` | 8 | 11 | `abababcc` | consonant | subtype of `oitava` |
| `novena` | 9 | any | any | any |  |
| `copla_real` | 10 | 8 | 25 schemes, e.g. `aababccdcd` | consonant | refines `décima_antiga` |
| `décima_antiga` | 10 | 8 | two quintillas, which may share rhymes (175 schemes, e.g. `abaabcbccb`) | consonant |  |
| `espinela` | 10 | 8 | `abbaaccddc` | consonant | refines `décima_antiga` |
| `ovillejo` | 10 | 8-4-8-4-8-4-8-8-8-8, 8-3-8-3-8-3-8-8-8-8 or 11-3-11-3-11-3-11-11-11-11 | `aabbcccddc` | consonant | refines `copla_de_pé_quebrado` (the 8-syllable entries) |
| `seguidilla_chamberga` | 10 | 7-5-7-5-3-7-3-7-3-7 | `-a-abbccdd` | per rhyme |  |
| `romance` | 4 or more; 2 or 3 in a series | 8 | `-a` repeated | assonant | refines `octavilla`, `sextilla` |
| `romancillo` | 4 or more; 2 or 3 in a series | up to 7 | `-a` repeated | assonant | refines `octavilla`, `sextilla` |
| `romance_arte_maior` | 5 or more; 2 to 4 in a series | 9 or more | `-a` repeated | assonant | refines `oitava`, `sexteto` |
| `silva_arromanzada` | 5 or more | 7 and 11 | `-a` repeated | assonant |  |
| `silva` | 9 or more | 7 and 11, at least one of each | free; every line should rhyme (`1` repeated), some may not | consonant |  |

"In a series": shorter blocks of a romance get the type only when they
continue the romance in a neighbouring block; see [Short blocks of a
romance](#short-blocks-of-a-romance).

Every type with a meter has a minimum meter similarity, 0.85 unless the
entry sets its own; see [Which entries are
candidates](#which-entries-are-candidates).

### Poem types

| Poem type | Lines | Stanzas | Syllables | Rhyme |
|---|---|---|---|---|
| `haiku` | 3 | one, 3 lines | 5-7-5 | none |
| `romance` | 4 or more, even | `romance` | 8 | assonant |
| `romancillo` | 4 or more, even | `romancillo` | up to 7 | assonant |
| `romance_arte_maior` | 4 or more, even | `romance_arte_maior` | 9 or more | assonant |
| `silva` | 2 or more | `silva` | 7 and 11 | consonant |
| `silva_arromanzada` | 4 or more | `silva_arromanzada` | 7 and 11 | assonant |
| `soneto` | 14 | 4-4-3-3: `cuarteto` or `serventesio` twice, `terceto` twice | 9 or more | consonant |
| `soneto_con_estrambote` | 17 or more | as `soneto`, then `terceto` | 9 or more | consonant |
| `sonetillo` | 14 | 4-4-3-3: `redondilla` or `cuarteta` twice, `tercerilla` twice | up to 8 | consonant |
| `cosaute` | 6 or more, multiple of 3 | `aab` repeated, refrain in the third line | any | either |

Caparrós and Paraíso call the romance in hendecasyllables romance heroico.
From v1.3.0 Gators uses instead the label `romance_arte_maior` (name also
used by Rantanplan) for romances in lines of 9 or more syllables, which the
sources do not name otherwise. It also uses the label `romance_arte_maior`
for typographic stanzas within these types of romances. In itself, a romance
is not stanzaic: its `romance`, `romancillo` or `romance_arte_maior` "stanzas"
are the blocks the edition prints it in, such as the quatrains referred to by
Paraíso as "romance en cuartetas". The assonance stays the same through the
whole poem, across these blocks. Gators checks this for short blocks (see
[Short blocks of a romance](#short-blocks-of-a-romance)): blocks of two or
three lines for `romance` and `romancillo`, and also quatrains for
`romance_arte_maior`. It scores longer blocks on their own, so longer blocks
whose assonance changes from block to block can still be output as romance
stanzas. Octosyllabic quatrains with their own assonance are `cantar` or
`cuarteta_asonantada`.

## Rhyme schemes

Observed schemes (`stanza_rhyme_pattern` in the output) have one letter per
line, the same letter for lines that rhyme together, and `-` for lines that
rhyme with nothing in the stanza.

Expected schemes (`patterns` in the entries) can also use:

| Symbol | Meaning |
|---|---|
| a letter | lines with the same letter rhyme together; lines with different letters do not rhyme |
| `-` | free: the line is not checked |
| `0` | the line must not rhyme |
| `1` | the line must rhyme |
| `*` | any scheme: the rhyme scheme is not scored |

An entry can list several `patterns`; the one that gives the best score is
used.

## Stanza types

### Which entries are candidates

An entry is a candidate for a stanza when:

- the stanza has `stanza_length` lines, or, for entries with
  `repeat_pattern: true`, at least `min_verses` lines (by default, the
  length of the pattern), the pattern being repeated to the stanza's length
  (`-a` gives `-a-a-a...`);
- its meter similarity is at least `min_meter_similarity`, or 0.85 when the
  entry has a meter but no `min_meter_similarity` (a block far from a type's
  meter is not that type: it falls to other types, or gets no type);
- the stanza has meter, when the entry has `requires_meter: true` (types
  defined mainly by their meter, such as `silva`);
- its rhyme scheme similarity is at least `min_pattern_similarity`, when the
  entry has one.

### Short blocks of a romance

A romance can be printed in blocks of two or three lines, or in quatrains.
Such a block on its own says little: two octosyllables with an assonant
second line are not a romance. Entries with `continuity_min_verses` and
`continuity_max_lines` (`romance`, `romancillo`, `romance_arte_maior`) accept
blocks from `continuity_min_verses` lines (below their `min_verses`), but a
block of up to `continuity_max_lines` lines gets the type only when:

- an even line shares its assonance with a rhymed line of the previous or
  next stanza, and that stanza's first-round type (see [Two
  rounds](#two-rounds)) is the same type;
- for blocks of fewer than four lines, the odd lines do not rhyme: in a
  romance only the even lines rhyme (otherwise couplets such as `ab ba ba ab`,
  whose even lines rhyme with the odd lines of a neighbouring couplet, would
  make one another romances).

Otherwise the block falls to its other candidates, or gets no type. Rhyme
detection does not use these shorter blocks.

### Score

The score is the average of the following similarities, leaving out those
that do not apply (an entry without meter, a stanza without meter in the
input, a `*` scheme...):

- **Rhyme scheme**: the share of checks that the observed scheme passes. There
  is one check for each line marked `0` or `1`, and one for each pair of lines
  with letters in the expected scheme (rhyme or no rhyme).
- **Meter**: see [Meter](#meter).
- **Rhyme type**: the share of expected rhyming pairs whose rhyme is of the
  expected type, `asonante` or `consonante` (`rhyme_kind`, or `rhymes` for a
  type per letter, such as `{"a": "both", "b": "asonante"}`). Pairs expected
  as `both` are not checked. When the scheme expects no pairs (`*` or `1`,
  e.g. `sexteto`, `sextilla`, `silva`), it is the share of the observed
  rhyming pairs that are of the expected type. Two lines rhyme in consonance when their whole
  rhyme endings are the same.
- **Verse types**: No entry uses it at present (verse types are experimental).
  1 if the lines' `verse_type` values are exactly those in  `verse_types`,
  otherwise 0.

### Two rounds

Stanza types are chosen in two rounds, so that the types found in the rest of
the poem count:

1. Each stanza's best-scoring type is found.
2. Short blocks of a romance that do not continue a neighbour's assonance
   lose that candidate (see [Short blocks of a
   romance](#short-blocks-of-a-romance)), and the first round is recomputed.
   Stanzas left without candidates get no type and are not counted below.
3. For each type, the poem score is the share of the stanzas with candidates
   that won it in the first round. For a type that won no stanza, it is
   `1 / (number of stanzas + number of candidate types for stanzas of that length)`.
   Each candidate's final score is the average of its own score and its poem
   score, and the best one is chosen.

The output's `stanza_type_score` is this final score, except in a poem of a
single stanza: there the poem score only breaks ties between candidates, and
the output score is the stanza's own score (how often a type wins in a
one-stanza poem says nothing about the stanza). There is no minimum: the
best type is always output, and a stanza without candidates gets no type.
`--stanza-scores` shows both parts (`score`, `score_poem`) and the final score
(`score_with_poem`).

### Subtypes and refinements

Two keys relate an entry to a broader type:

- `parent_type`: the entry is a subtype. If it wins, the output has the
  parent as `stanza_type` and the entry as `stanza_subtype`. If the parent
  wins, its best subtype is added as `stanza_subtype` when it scores at least
  0.8. An entry can compare another score instead, with
  `subtype_selection_component` (e.g. `meter_similarity`) and
  `subtype_selection_threshold`.

  It is mostly, but not always, a poetic subtype. When it isn't, it reflects
  the implementation of the pattern matching algorithm.
- `refines_type`: the entry replaces another type (one or a list). If the
  other type wins and the refinement scores at least 0.8 (its score averaged
  with its poem score, as in the second round; subtypes are compared on their
  own score), the refinement is output as `stanza_type`, and the other type
  does not appear in the output.
  For example, `cantar` refines `romance`: an octosyllabic `-a-a` quatrain
  that wins as `romance` is output as `cantar`.

  This is a precedence rule, not a hierarchy: the refinement is not a kind of
  the type it replaces. It is mostly used where a broad type would otherwise
  take the stanza: `octavilla` and `sextilla` accept any rhyme in 8 and 6
  lines of up to 8 syllables, so a romancillo of 8 or 6 lines fits them
  perfectly; `romancillo` refines them so that such stanzas are output as
  `romancillo`, a type of the romance family, not of `octavilla` or
  `sextilla`.

### Meter

`meter` is a list of syllable counts. A line's similarity to an expected count
is the smaller count divided by the larger (8 against 11: 8/11 = 0.73), and
the stanza's meter similarity is the average over its lines. How the list is
read depends on `meter_kind` and `repeat_meter`:

| Keys | Meaning |
|---|---|
| `meter: [11, 11, 11, 5]` | the counts of each line, in order |
| `meter: [8], repeat_meter: true` | every line has 8 syllables |
| `meter: [9], meter_kind: "min"` | every line has at least 9 syllables |
| `meter: [8], meter_kind: "max"` | every line has at most 8 syllables |
| `meter: [7, 11], meter_kind: "range"` | every line has from 7 to 11 syllables |
| `meter: [7, 11], meter_kind: "mixed"` | every line has 7 or 11 syllables, with both counts present |

For `mixed`, each line is compared with its closest count, and the
similarity is 0 if more than 80% of the lines are closest to the same count
(a stanza of hendecasyllables is not a mix of 7 and 11). An entry can
replace this rule with `min_lines_per_meter`: each count must be the closest
one for at least that many lines (`silva`: 1, a single 7 among 11s is
enough; `lira`: 2, as in every ordering given by the sources).

### Rhyme detection

The stanza types also help rhyme detection. When the lines of a stanza can be
grouped by assonance or by consonance, both resulting schemes are scored
against the stanza entries (rhyme scheme, meter and rhyme type), and the
score is part of the choice. `detection_rhyme_kind` replaces `rhyme_kind` in
this step only. The hard limits of stanza typing (meter floors,
`min_pattern_similarity`, `requires_meter`) are not applied in this step.

## Poem types

### Which entries are candidates

An entry is a candidate when the poem has at least `min_verses` lines and,
with `length_multiple`, a number of lines divisible by it.

### Score

The score is the average of the similarities that apply:

| Similarity | Compares | Keys |
|---|---|---|
| `pattern_similarity` | the rhyme scheme of the whole poem | `patterns`, `repeat_pattern` |
| `meter_similarity` | the syllable counts of all lines, as for stanzas | `meter`, `meter_kind`, `repeat_meter` |
| `rhyme_type_similarity` | the rhyme types, as for stanzas | `rhyme_kind`, `rhymes` |
| `stanza_type_similarity` | the share of stanzas of one type, or the stanza types in order | `stanza_type`, or `stanza_types` (a list of allowed types per stanza) and `extra_stanza_type` |
| `refrain_similarity` | refrains at given positions | `refrain` |
| `stanza_length_similarity` | the number of lines of each stanza | `stanza_lengths`, `extra_stanza_length` |
| `verse_count_similarity` | the number of lines (smaller / larger) | `verse_count` |
| `stanza_count_similarity` | the number of stanzas (smaller / larger) | `stanza_count`, or `min_stanza_count` |

`extra_stanza_type` and `extra_stanza_length` describe stanzas after those
listed, as in the `soneto_con_estrambote`.

A line is a refrain when its text, ignoring case and punctuation, occurs more
than once in the poem. `refrain.positions` gives the line numbers within each
stanza (or each unit of `length_multiple` lines, in a one-stanza poem) that
must be refrains; with `repeat_across_stanzas`, they must also have the same
text across stanzas.

### Hard requirements

The score is 0, whatever the other similarities, when:

- the entry has `stanza_lengths` and the stanza lengths do not match it;
- the entry has a `refrain` with `required: true` and the refrains do not
  match it;
- one of the similarities listed in `required_components` (`pattern`,
  `meter`, `rhyme_type`, `stanza_type`) is not exactly 1. The haiku uses it:
  without it, any three-line poem would get perfect counts.

### Output

The best entry is output when it scores at least 0.8; `parent_type` and
`refines_type` work as for stanzas. Below 0.8, the poem type is:

- the stanza type, for a one-stanza poem;
- `Serie de` and the stanza type, when all stanzas have the same type;
- `-` otherwise.

`set_stanza_type` replaces the stanza type of every line when the entry is
output (the haiku sets it to `haiku`).

## Other keys

`notes` and `sources` document an entry (definitions, references, why a
threshold was chosen); they do not affect the scores.

## Score files

`--stanza-scores` and `--poem-scores` write one row for each candidate entry,
with its similarities, its observed and expected scheme and meter, and
`selected`, whether it was output. They show why a type was or was not
chosen.

## References

- Domínguez Caparrós, José (2014). *Métrica española*. Madrid: UNED.
- Paraíso, Isabel (2000). *La métrica española en su contexto románico*.
  Madrid: Arco/Libros.
- Rodríguez Fer, Claudio (1991). *Arte literaria*. Vigo: Edicións Xerais de
  Galicia.
- Jauralde Pou, Pablo (2020). *Métrica española*. Madrid: Cátedra.
