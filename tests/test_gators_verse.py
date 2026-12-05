import itertools

import pandas as pd
import pytest

from gators_verse import analyze, annotate, transcribe
from gators_verse.patterns import load_patterns, relation_targets
from gators_verse.pipeline import gama_available, read_poem_text
from gators_verse.rhyme import rhyme_ending
from gators_verse.transcription import rhyme_text

# Two abba quatrains from the test corpus, with their gold meter: only the
# meter tells the redondilla (octosyllables) from the cuarteto (hendecasyllables).
REDONDILLA = [
    ("-Ña muller, pilla esa roca", 8, "3 4 5 7"),
    ("e déixate de ir á misa,", 8, "2 5 7"),
    ("pensa que non tés camisa", 8, "1 4 5 7"),
    ("e fía unha mazaroca.", 8, "2 3 7"),
]
CUARTETO = [
    ("Muitos qu'ás tuas ordes pelearon,", 11, "1 4 6 10"),
    ("E as suas roxas faixas che deberon,", 11, "2 4 6 10"),
    ("En cuanto os sumos grados atingueron,", 11, "4 6 10"),
    ("Po-los pátridos eidos suspiraron.", 11, "3 6 10"),
]


def make_table(stanza, with_meter=True):
    df = pd.DataFrame(stanza, columns=["text", "metrical_syllables", "stressed_syllables"])
    df.insert(0, "poem_id", 1)
    df.insert(1, "stanza_n", 1)
    df["transcription"] = transcribe(df["text"].tolist())
    if not with_meter:
        df = df.drop(columns=["metrical_syllables", "stressed_syllables"])
    return df


def test_rhyme_ending_starts_at_last_stressed_vowel():
    assert rhyme_ending('"ew "bEN "biN es".tar o "mow.tSo') == ("ow.tSo", ["o", "o"])


def test_unstressed_last_word_gets_stress_on_first_syllable():
    # "lua" without its accent: the rhyme must not start in the previous word.
    assert rhyme_ending('mis.te".rjo.sa lu.a')[0] == "u.a"


def test_rhyme_text_keeps_normalization_that_only_adds_accents():
    assert rhyme_text("a fermosa lua", "a fermosa lúa") == "a fermosa lúa"


def test_rhyme_text_rejects_normalization_that_changes_spelling():
    # "camino" -> "camiño" changes the sounds the poet rhymed.
    assert rhyme_text("polo camino", "polo camiño") == "polo camino"


def test_redondilla_and_cuarteto_differ_by_meter():
    results, _, _ = annotate(make_table(REDONDILLA))
    assert results["rhyme"].tolist() == ["a", "b", "b", "a"]
    assert set(results["stanza_type"]) == {"redondilla"}
    results, _, _ = annotate(make_table(CUARTETO))
    assert results["rhyme"].tolist() == ["A", "B", "B", "A"]  # arte maior
    assert set(results["stanza_type"]) == {"cuarteto"}


def test_rhymes_without_meter():
    # Without meter, letters stay lowercase: the line length is unknown.
    results, _, _ = annotate(make_table(CUARTETO, with_meter=False))
    assert results["rhyme"].tolist() == ["a", "b", "b", "a"]


def test_annotate_keeps_input_columns_and_order():
    table = make_table(REDONDILLA)
    results, _, _ = annotate(table)
    assert results["text"].tolist() == table["text"].tolist()


def test_read_poem_text_splits_stanzas_on_blank_lines():
    table = read_poem_text("uno\ndous\n\n\ntres\n")
    assert table["stanza_n"].tolist() == [1, 1, 2]
    assert table["text"].tolist() == ["uno", "dous", "tres"]


def poem_text(stanza):
    return "\n".join(text for text, _, _ in stanza)


def test_analyze_text_without_gama_warns_and_finds_rhymes():
    with pytest.warns(UserWarning, match="no syllable column"):
        results, _, _ = analyze(poem_text(REDONDILLA), use_gama=False)
    assert results["rhyme"].tolist() == ["a", "b", "b", "a"]


@pytest.mark.skipif(not gama_available(), reason="gama-verse not installed")
def test_analyze_text_with_gama_gets_meter_and_stanza_type():
    results, _, _ = analyze(poem_text(REDONDILLA))
    assert results["metrical_syllables"].tolist() == [8, 8, 8, 8]
    assert set(results["stanza_type"]) == {"redondilla"}


def test_assonant_lines_keep_their_letter_in_a_stanza_read_as_consonant():
    # Test corpus poem 33, stanzas 14-16, a romance in á-o. Stanza 15 is read
    # as consonant (-ados); its line "bafo" only assonates, but must still
    # share the letter of "trayo" and "sanos" in stanza 14, read as assonant.
    stanzas = [
        ["—Tribuno d'os servos.", "Meus nenos che trayo;", "Doentes ch'os deixo,",
         "Devólvemos sanos."],
        ["Pois cecais que tan pronto Iles chegue", "O calor meciñal d'o teu bafo,",
         "Os meus nenos entangarañidos", "Quedarán desentangarañados."],
        ["Todos éles naceron saniños", "Cal repôlos en horto pechado.",
         "Mais despois, non sey cómo, torcéronse", "E tortiños están ¡mal pocados!"],
    ]
    df = pd.DataFrame(
        [(1, n, line) for n, stanza in enumerate(stanzas, start=1) for line in stanza],
        columns=["poem_id", "stanza_n", "text"],
    )
    df["transcription"] = transcribe(df["text"].tolist())
    rhyme = annotate(df)[0]["rhyme"].tolist()
    trayo, sanos, bafo, pechado = rhyme[1], rhyme[3], rhyme[5], rhyme[9]
    assert trayo == sanos == bafo == pechado


def test_decima_antiga_is_two_quintillas_that_may_share_rhymes():
    # Two quintillas, the second reusing the rhyme -ido: not a copla_real
    # (four different rhymes), but a décima_antiga.
    lines = ["Vou camiñando ao luar", "polo camiño esquecido", "sen ninguén a quen amar,",
             "baixo o ceo a camiñar", "co corazón tan ferido.", "A noite chega silente",
             "e o vento leva o xemido", "polo bosque, lentamente,", "baixo a lúa transparente,",
             "como un vello perdido."]
    results, _, _ = annotate(make_table([(line, 8, "7") for line in lines]))
    assert "".join(results["rhyme"]) == "abaabcbccb"
    assert set(results["stanza_type"]) == {"décima_antiga"}


def test_two_quatrains_and_a_couplet_are_not_a_decima_antiga():
    lines = ["Vou camiñando ao luar", "polo camiño esquecido", "co corazón tan ferido",
             "sen ninguén a quen amar.", "A noite chega silente", "coa súa negra figura,",
             "chea de fonda tristura,", "baixo a lúa transparente,", "e eu sigo o meu carreiro",
             "como un vello romeiro."]
    results, _, _ = annotate(make_table([(line, 8, "7") for line in lines]))
    assert "".join(results["rhyme"]) == "abbacddcee"
    assert "décima_antiga" not in set(results["stanza_type"])


def test_analyze_keeps_input_syllables_without_stresses():
    # Syllables alone count as meter: gama-verse must not rescan and overwrite
    # them. Without stresses, verse types are not computed.
    table = make_table(REDONDILLA).drop(columns=["stressed_syllables", "transcription"])
    table["metrical_syllables"] = 9  # differs from what a scansion would give
    results, _, _ = analyze(table)
    assert results["metrical_syllables"].tolist() == [9, 9, 9, 9]
    assert "stressed_syllables" not in results.columns
    assert results["verse_type"].eq("").all()


def test_pattern_files_refer_only_to_defined_types():
    stanza_entries = load_patterns("stanza_patterns.json")
    poem_entries = load_patterns("poem_patterns.json")
    stanza_types = {entry["stanza_type"] for entry in stanza_entries}
    poem_types = {entry["poem_type"] for entry in poem_entries}
    for entry in stanza_entries:
        for key in ("parent_type", "refines_type"):
            assert set(relation_targets(entry, key)) <= stanza_types, (entry["stanza_type"], key)
    for entry in poem_entries:
        referenced = set(relation_targets(entry, "stanza_type"))
        referenced |= set(relation_targets(entry, "extra_stanza_type"))
        for allowed in entry.get("stanza_types", []):
            referenced |= set(allowed)
        assert referenced <= stanza_types, (entry["poem_type"], referenced - stanza_types)
        for key in ("parent_type", "refines_type"):
            assert set(relation_targets(entry, key)) <= poem_types, (entry["poem_type"], key)


def canonical_scheme(scheme):
    """Rename the rhyme letters in order of appearance: cdccd -> abaab."""
    letters = {}
    for letter in scheme:
        letters.setdefault(letter, "abcd"[len(letters)] if len(letters) < 4 else "?")
    return "".join(letters[letter] for letter in scheme)


def test_decima_antiga_is_two_quintillas():
    entries = {entry["stanza_type"]: entry for entry in load_patterns("stanza_patterns.json")}
    quintillas = entries["quintilla"]["patterns"]
    expected = set()
    for first, second in itertools.product(quintillas, repeat=2):
        # the second quintilla's two rhymes: new or from the first one
        for a, b in itertools.permutations("abcd", 2):
            expected.add(canonical_scheme(first + second.translate(str.maketrans("ab", a + b))))
    decima = set(entries["décima_antiga"]["patterns"])
    assert decima == expected
    assert set(entries["copla_real"]["patterns"]) <= decima
