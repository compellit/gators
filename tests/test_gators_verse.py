import itertools

import pandas as pd
import pytest

from gators_verse import analyze, annotate, transcribe
from gators_verse.patterns import (
    DEFAULT_MIN_METER_SIMILARITY,
    load_patterns,
    meets_min_meter_similarity,
    relation_targets,
    stanza_meter_similarity,
)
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
    # Two quintillas, the second reusing the rhyme -ar: not a copla_real
    # (four different rhymes), but a décima_antiga.
    # Xosé Pérez Ballesteros, "As partixas", in Foguetes (1888), stanza 1.
    lines = ["Nunha lancha das de Miño", "(Non ben chegou a atracar)", "De sardiñas, con modiño,",
             "Cada parte en seu lotiño", "Coida o Trancho de formar;", "Fai dous quiñós, pero Enchentas",
             "Dille ó acabar de contar:", "«¿Con que pra ti cincocentas?...",
             "¿Laadrón?... mentras ¡qu'eu quinientas", "Solasmentes vou levar!"]
    results, _, _ = annotate(make_table([(line, 8, "7") for line in lines]))
    assert "".join(results["rhyme"]) == "abaabcbccb"
    assert set(results["stanza_type"]) == {"décima_antiga"}


def test_two_quatrains_and_a_couplet_are_not_a_decima_antiga():
    # Xosé Pérez Ballesteros, "Os fillos de Noé", in Foguetes (1888), stanza 1:
    # two redondillas and two lines that rhyme only with the next stanza.
    lines = ["Perguntando Bernabé", "Ós nenos da súa escola", "(Tendoos todos en riola)",
             "Polos fillos de Noé", "Ningún a contestación", "Ll'acerta dos picariños,",
             "I eso que en moitos modiños", "Lles fixo a comparación",
             "Con Ricardo , Andrés , Manoel ;", "E o pai destes, Don Firmín ;"]
    results, _, _ = annotate(make_table([(line, 8, "7") for line in lines]))
    assert "".join(results["rhyme"]).startswith("abbacddc")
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


# Rules added in 1.2.0. The examples are stanzas from the corpus (TILG and
# public-domain editions), quoted with their source; the meter is the corpus
# scansion.

def stanza_entry(stanza_type):
    return next(entry for entry in load_patterns("stanza_patterns.json")
                if entry["stanza_type"] == stanza_type)


def make_poem(stanzas):
    """One poem from stanzas given as lists of (text, metrical syllables)."""
    df = pd.DataFrame(
        [(1, n, text, syllables) for n, stanza in enumerate(stanzas, start=1)
         for text, syllables in stanza],
        columns=["poem_id", "stanza_n", "text", "metrical_syllables"],
    )
    df["transcription"] = transcribe(df["text"].tolist())
    return df


def stanza_types(stanzas):
    results, _, _ = annotate(make_poem(stanzas))
    return results.groupby("stanza_n", sort=True)["stanza_type"].first().tolist()


def test_default_meter_floor_applies_unless_the_entry_sets_its_own():
    entry = {"meter": [8]}
    assert not meets_min_meter_similarity(entry, DEFAULT_MIN_METER_SIMILARITY - 0.01)
    assert meets_min_meter_similarity(entry, DEFAULT_MIN_METER_SIMILARITY)
    assert meets_min_meter_similarity({"meter": [8], "min_meter_similarity": 0}, 0.1)
    # Stanzas without meter are not affected, unless the type requires meter.
    assert meets_min_meter_similarity(entry, None)
    assert not meets_min_meter_similarity({"meter": [7, 11], "requires_meter": True}, None)


def test_min_lines_per_meter():
    silva, lira = stanza_entry("silva"), stanza_entry("lira")
    # silva: at least one line of each length
    assert stanza_meter_similarity([11] * 9, silva) == 0
    assert stanza_meter_similarity([11] * 8 + [7], silva) > 0.95
    # lira: at least two of each; four 11s and one 7 are not a lira
    assert stanza_meter_similarity([11, 11, 7, 11, 11], lira) == 0
    assert stanza_meter_similarity([7, 11, 7, 7, 11], lira) == 1


def test_romancillo_floor_excludes_lines_of_ten_and_six():
    romancillo = stanza_entry("romancillo")
    score = stanza_meter_similarity([10, 6, 10, 6], romancillo)
    assert not meets_min_meter_similarity(romancillo, score)


# Galo Salinas, "A fiada", in ¡Lenda de horrore! (1894), stanzas 3 and 4.
ROMANCE_BLOCK = [("Habían de seren quince", 8), ("as mociñas congregadas", 8),
                 ("e con tantas ¡vaiche boa!", 8), ("non tiña descanso a fala,", 8),
                 ("e antre contos, mal ou ben,", 8), ("a aldea despelexaban.", 8)]
ROMANCE_COUPLET = [("─«Que Pepa volveu da vila»", 8), ("«cuase de todo esmirrada».", 8)]


def test_two_line_block_continuing_a_romance_is_a_romance():
    assert stanza_types([ROMANCE_BLOCK, ROMANCE_COUPLET]) == ["romance", "romance"]


def test_two_line_block_alone_is_not_a_romance():
    assert stanza_types([ROMANCE_COUPLET]) != ["romance"]


def test_couplets_with_rhymed_odd_lines_are_not_a_romance():
    # Xosé Pérez Ballesteros, "Un sabio de polaina", in Foguetes (1888):
    # couplets ab ba ba ab. Each shares a rhyme with its neighbour, but its odd
    # line rhymes too, so the couplets do not make one another romances.
    couplets = [
        [("Poñense dous a falar,", 8), ("E, de camiño, a beber;", 8)],
        [("─¿Vusté qu'edá vén a ter?", 8), ("Oieus'a un perguntar;", 8)],
        [("─Corenta anos, ó meu ver", 8), ("Ou... cincoenta ¡poida dar!", 8)],
        [("─¡É, de máis, tanto iñorar!", 8), ("¡Non sei qu'eso poida ser!", 8)],
    ]
    assert "romance" not in stanza_types(couplets)


def test_one_stanza_poem_reports_the_stanza_own_score():
    # One line too short for arte maior: the stanza's own fit is below 1. In a
    # poem of two such stanzas the reported score also counts the poem (where
    # cuarteto always wins); with a single stanza it is the stanza's own score.
    stanza = [(text, 8 if n == 0 else syllables)
              for n, (text, syllables, _) in enumerate(CUARTETO)]
    one, _, _ = annotate(make_poem([stanza]))
    two, _, _ = annotate(make_poem([stanza, stanza]))
    assert set(one["stanza_type"]) == set(two["stanza_type"]) == {"cuarteto"}
    assert float(one["stanza_type_score"].iloc[0]) < float(two["stanza_type_score"].iloc[0])


def test_lira_accepts_paraiso_variant_abaab():
    # Juan Antonio Saco y Arce, "A Xesús", in Poesías (1869), stanza 1.
    lira = [("A Ti, meu Dios bondoso,", 7), ("A Ti, meu curazón, drento fervendo,", 11),
            ("O voo ergue fogoso,", 7), ("No teu seo amoroso", 7),
            ("Cubizando pousar, teu sempre sendo;", 11)]
    assert stanza_types([lira]) == ["lira"]


def test_five_lines_with_four_hendecasyllables_are_not_a_lira():
    # Francisco María de la Iglesia, "Á Galicia", in Album de la Caridad
    # (1862), stanza 1: ABaBA in 11-11-7-11-11.
    quinteto = [("No sagro Pindo que hastra o ceu levanta", 11), ("Do Ézaro ó pé garrida testa", 11),
                ("E bica a súa pranta", 7), ("Dourado mare donde en louca festa", 11),
                ("A leda Silfe coa Serena canta;", 11)]
    assert stanza_types([quinteto]) == ["quinteto"]


def test_assonant_quatrain_of_sevens_and_elevens_is_a_cuarteto_lira():
    # Paraíso, p. 242: Bécquer's 11- 7a 11- 7a quatrains are cuartetos lira.
    # Fernando García Acuña, "Cala co conto", in Orballeiras (1887), stanza 1.
    quatrain = [("─Vouche contar un conto, e non o digas", 11), ("A nadia, miña rula;", 7),
                ("Un conto, qu'a verdá, pode ser certo,", 11), ("Escoitao, pois, Farruca :", 7)]
    assert stanza_types([quatrain]) == ["cuarteto_lira"]


def test_endecha_real_takes_precedence_over_cuarteto_lira():
    # Rosalía de Castro, "¿Porqué?", in Follas novas (1880), stanza 3.
    endecha = [("¡Mala morte vos mate", 7), ("Antes de que aquí entredes!...", 7),
               ("D’os probes, ô sentirvos,", 7), ("Os corazos, cal baten tristemente!", 11)]
    assert stanza_types([endecha]) == ["endecha_real"]


def test_assonant_quatrain_in_seven_eleven_is_not_an_endecha_real():
    # Rosalía de Castro, "Ruinas", in Follas novas (1880), stanza 5:
    # 7-11-7-11, meter similarity 0.91 against the endecha real's 7-7-7-11.
    quatrain = [("Xa n'o lare sagrado", 7), ("Lume n'encende a nay ô son d'un rezo,", 11),
                ("E d'a tisnada pedra", 7), ("A borralliña os ventos xa barreron;", 11)]
    assert stanza_types([quatrain]) == ["cuarteto_lira"]


def test_short_silva_arromanzada():
    # Rosalía de Castro, Follas novas (1880), "XIV", stanza 1: eight lines.
    silva = [("Aquel romor de cántigas e risas", 11), ("Ir, vir, algarear,", 7),
             ("Aquel falar de cousas que pasaron", 11), ("Y outras que pasarán:", 7),
             ("Aquela, en fin, vitalidade inquieta", 11), ("Xuvenil, tanto mal", 7),
             ("Me fixo, que lles dixen:", 7), ("Ivos e non volvás.", 7)]
    assert stanza_types([silva]) == ["silva_arromanzada"]


def test_romance_in_eight_line_blocks_is_not_an_octavilla():
    # Juan Barcia Caballero, Rimas (1891), stanza 1.
    romance = [("En noite escura, acochado", 8), ("nun curruncho do aposento", 8),
               ("pecho os ollos pra durmirme,", 8), ("qu'en durmirme poño empeño.", 8),
               ("Pecho os ollos, pecho os ollos", 8), ("que ver nada xa non quero,", 8),
               ("e diante de min me bailan", 8), ("os meus tolos pensamentos.", 8)]
    assert stanza_types([romance]) == ["romance"]


def test_hendecasyllabic_ovillejo():
    # Manuel Lois Vázquez, "O sacreto da tomba", in Brisas gallegas (1887),
    # stanza 12.
    ovillejo = [("─Acaso me conoces dende mozo?", 11), ("─Conozo.", 3),
                ("─¿I o nome qu'o vicario a min me deo?", 11), ("─ Mateo.", 3),
                ("─¡Sombra ti matasme con tals gunías!", 11), ("─Hai moitos días.", 5),
                ("─¡Por Dios, deixáme coas melanconías", 11),
                ("que sin piedá me ron o corazón!", 11),
                ("─Desque por el alento tal pasión", 11),
                ("a Mateo eu conozo hai moitos días.", 11)]
    assert stanza_types([ovillejo]) == ["ovillejo"]


def test_copla_de_pe_quebrado_of_three_lines():
    # Benito Losada, "A festa de Gundián", in Soaces d'un vello (1886),
    # stanzas 16 and 17.
    tercets = [[("Bailarei; pois fago uns puntos!", 8), ("non os fan, non, todos xuntos", 8),
                ("coma min", 4)],
               [("«O qu'adoita de bailare;", 8), ("nunca quedo pode estare»", 8),
                ("Así din", 4)]]
    assert stanza_types(tercets) == ["copla_de_pé_quebrado"] * 2
