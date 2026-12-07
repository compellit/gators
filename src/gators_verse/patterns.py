"""Helpers shared by rhyme, stanza and poem analysis.

A poem is held as ``poem_data``: a dict from verse number (1, 2, ...) to a dict
with that verse's data (rhyme ending, meter, rhyme class, stanza number...).

Rhyme schemes are written as patterns: one character per line, the same letter
for lines that rhyme together, ``-`` for an unrhymed line. Expected patterns in
the pattern files may also use ``0`` (must not rhyme), ``1`` (must rhyme, with
any other line) and ``*`` (any pattern). See docs/STANZA_AND_POEM_TYPES.md.
"""

import json
import string
from pathlib import Path

DATA_DIR = Path(__file__).resolve().parent / "data"
MIXED_METER_DOMINANCE_THRESHOLD = 0.8
# Floor on the meter similarity of every stanza type with a meter, unless
# the entry sets its own min_meter_similarity: a block far from a type's
# meter is not that type (it falls to other types, or gets no type).
DEFAULT_MIN_METER_SIMILARITY = 0.85


def load_patterns(file_name):
    """Read a pattern file (a list of entries) from the package data."""
    with (DATA_DIR / file_name).open(encoding="utf-8") as handle:
        return json.load(handle)


def relation_targets(entry, relation_key):
    value = entry.get(relation_key)
    if value is None:
        return []
    if isinstance(value, list):
        return value
    return [value]


def relation_matches(entry, relation_key, target):
    return target in relation_targets(entry, relation_key)


def get_stanzas(poem_data):
    stanzas = {}

    for verse, data in poem_data.items():
        stanzas.setdefault(data["stanza"], []).append((verse, data))

    return {stanza_n: sorted(stanza) for stanza_n, stanza in stanzas.items()}


def make_pattern(values):
    labels = {}
    pattern = []
    alphabet = string.ascii_lowercase + string.ascii_uppercase + string.digits

    for value in values:
        if value is None:
            pattern.append("-")
        elif value not in labels:
            labels[value] = alphabet[len(labels) % len(alphabet)]
            pattern.append(labels[value])
        else:
            pattern.append(labels[value])

    return "".join(pattern)


def expand_pattern(pattern, observed_length):
    pattern = pattern.replace(" ", "")
    if pattern == "*":
        return pattern
    if len(pattern) == observed_length:
        return pattern
    repeats = (observed_length + len(pattern) - 1) // len(pattern)
    return (pattern * repeats)[:observed_length]


def entry_allowed_for_length(entry, observed_length):
    if entry.get("repeat_pattern"):
        pattern_length = len(entry["patterns"][0].replace(" ", ""))
        return observed_length >= entry.get("min_verses", pattern_length)

    return observed_length == entry.get("stanza_length")


def observed_line_rhymes(pattern, index):
    return pattern[index] != "-"


def expected_line_relation(pattern, left_index, right_index):
    left = pattern[left_index]
    right = pattern[right_index]

    if "-" in (left, right):
        return None
    if left == "0" or right == "0":
        return False
    if "1" in (left, right):
        # "1" only says that the line rhymes (checked on its own in
        # stanza_pattern_similarity), not which line it rhymes with.
        return None
    return left == right


def meets_min_pattern_similarity(entry, pattern_score):
    # Hard constraint: an entry with "min_pattern_similarity" is not a
    # candidate when the observed rhyme pattern is too far from the
    # expected one (e.g. an unrhymed two-line stanza is not a pareado).
    # Wildcard patterns (score None) are not affected.
    threshold = entry.get("min_pattern_similarity")
    if threshold is None or pattern_score is None:
        return True
    return pattern_score >= threshold


def meets_min_meter_similarity(entry, meter_score):
    # Hard constraint, like min_pattern_similarity: forms defined by
    # their meter alone (rhyme pattern "----") are not candidates for
    # a stanza far from that meter, or they would take any quatrain
    # that no rhymed form fits. Stanzas without meter are not affected,
    # unless the entry has "requires_meter".
    # Types defined mainly by their meter ("requires_meter", e.g. silva) are
    # not candidates for a stanza without meter, or they would be chosen on
    # rhyme alone.
    if meter_score is None:
        return not entry.get("requires_meter")
    threshold = entry.get("min_meter_similarity", DEFAULT_MIN_METER_SIMILARITY)
    return meter_score >= threshold


def stanza_pattern_similarity(observed_pattern, expected_pattern):
    if expected_pattern == "*":
        return None

    matches = 0
    compared = 0

    for index, expected in enumerate(expected_pattern):
        if expected == "0":
            compared += 1
            if not observed_line_rhymes(observed_pattern, index):
                matches += 1
        elif expected == "1":
            compared += 1
            if observed_line_rhymes(observed_pattern, index):
                matches += 1

    for left_index in range(len(expected_pattern)):
        for right_index in range(left_index + 1, len(expected_pattern)):
            expected_relation = expected_line_relation(
                expected_pattern,
                left_index,
                right_index,
            )
            if expected_relation is None:
                continue

            compared += 1
            observed_relation = (
                observed_pattern[left_index] != "-"
                and observed_pattern[left_index] == observed_pattern[right_index]
            )
            if observed_relation == expected_relation:
                matches += 1

    if compared == 0:
        return None

    return matches / compared


def line_meter_similarity(observed, expected):
    if observed is None or expected is None:
        return None
    if observed == expected:
        return 1
    if observed <= 0 or expected <= 0:
        return 0
    return min(observed, expected) / max(observed, expected)


def boundary_meter_similarity(observed, expected, kind):
    if observed is None:
        return None
    if kind == "min" and observed >= expected:
        return 1
    if kind == "max" and observed <= expected:
        return 1
    return line_meter_similarity(observed, expected)


def stanza_meter_similarity(observed_meter, entry):
    meter = entry.get("meter")
    if not meter or any(value is None for value in observed_meter):
        return None

    kind = entry.get("meter_kind")
    scores = []

    if kind == "mixed":
        closest_counts = {expected: 0 for expected in meter}
        for observed in observed_meter:
            closest_distance = min(abs(observed - expected) for expected in meter)
            closest_meters = [
                expected
                for expected in meter
                if abs(observed - expected) == closest_distance
            ]
            for expected in closest_meters:
                closest_counts[expected] += 1
            scores.append(
                max(
                    line_meter_similarity(observed, expected)
                    for expected in closest_meters
                )
            )
        support = sorted(
            (count / len(observed_meter) for count in closest_counts.values()),
            reverse=True,
        )
        min_lines = entry.get("min_lines_per_meter")
        if min_lines is not None:
            # Instead of the dominance rule: every meter must be the closest
            # one for at least min_lines lines (silva: one 7 and one 11;
            # lira: two of each).
            if any(count < min_lines for count in closest_counts.values()):
                return 0
        elif (
            support
            and support[0] > MIXED_METER_DOMINANCE_THRESHOLD
            and (len(support) == 1 or support[1] <= 1 - MIXED_METER_DOMINANCE_THRESHOLD)
        ):
            return 0
    elif kind in ("min", "max"):
        expected = meter[0]
        for observed in observed_meter:
            scores.append(boundary_meter_similarity(observed, expected, kind))
    elif kind == "range":
        low, high = meter
        for observed in observed_meter:
            if low <= observed <= high:
                scores.append(1)
            else:
                scores.append(
                    max(
                        line_meter_similarity(observed, low),
                        line_meter_similarity(observed, high),
                    )
                )
    elif entry.get("repeat_meter") and len(meter) == 1:
        expected = meter[0]
        for observed in observed_meter:
            scores.append(line_meter_similarity(observed, expected))
    else:
        if len(meter) != len(observed_meter):
            return None
        for observed, expected in zip(observed_meter, meter):
            scores.append(line_meter_similarity(observed, expected))

    scores = [score for score in scores if score is not None]
    return sum(scores) / len(scores) if scores else None


def pair_type(left, right):
    if left["chosen_source"] == right["chosen_source"] == "asonante":
        return "asonante"
    if left["rhyme_tail"] == right["rhyme_tail"] and left["rhyme_tail"] not in (None, False, ""):
        return "consonante"
    return "asonante"


def observed_pair_data(stanza, observed_pattern):
    pairs = {}

    for left_index in range(len(stanza)):
        for right_index in range(left_index + 1, len(stanza)):
            if observed_pattern[left_index] == "-":
                continue
            if observed_pattern[left_index] != observed_pattern[right_index]:
                continue

            left = stanza[left_index][1]
            right = stanza[right_index][1]
            pairs[(left_index, right_index)] = pair_type(left, right)

    return pairs


def expected_pair_data(expected_pattern, rhymes=None, rhyme_kind=None):
    pairs = {}

    if expected_pattern == "*":
        return pairs

    for left_index in range(len(expected_pattern)):
        left = expected_pattern[left_index]
        if left in ("-", "0", "1"):
            continue
        for right_index in range(left_index + 1, len(expected_pattern)):
            if expected_pattern[right_index] != left:
                continue
            expected_type = rhymes.get(left) if rhymes else rhyme_kind
            pairs[(left_index, right_index)] = {
                "letter": left,
                "type": expected_type,
            }

    return pairs


def rhyme_type_similarity(observed_pairs, expected_pairs, rhyme_kind=None):
    if not expected_pairs and rhyme_kind not in ("asonante", "consonante"):
        return None

    if not expected_pairs:
        if not observed_pairs:
            return None
        matches = sum(1 for observed_type in observed_pairs.values() if observed_type == rhyme_kind)
        return matches / len(observed_pairs)

    compared = 0
    matches = 0

    for pair, expected in expected_pairs.items():
        expected_type = expected["type"]
        if expected_type in (None, "both"):
            continue
        compared += 1
        if observed_pairs.get(pair) == expected_type:
            matches += 1

    if compared == 0:
        return None

    return matches / compared


def format_pairs(pairs, max_pairs=50):
    formatted = [
        f"{left + 1}-{right + 1}:{value if isinstance(value, str) else value.get('type')}"
        for (left, right), value in sorted(pairs.items())
    ]
    if len(formatted) <= max_pairs:
        return formatted

    return {
        "total": len(formatted),
        "shown": formatted[:max_pairs],
        "truncated": True,
    }


def average_available(*scores):
    scores = [score for score in scores if score is not None]
    return sum(scores) / len(scores) if scores else None
