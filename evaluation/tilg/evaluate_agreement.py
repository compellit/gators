"""Inter-annotator agreement on stanza types and sonnets in the TILG sets.

second_annotation.tsv holds a second, independent annotation of part of the
TILG sets, made without seeing the first annotation or Gators' predictions:

- task "stanza": 26 poems of TILG sample (117 stanzas of more than one
  line), one label per stanza (stanzaTypeNarrow of its first line);
- task "poem": 20 poems of TILG sonnets, one label per poem
  (stanzaTypeBroad); a poem is a sonnet when its label is soneto or
  soneto_con_estrambote (the two are not told apart, as in
  evaluate_sonnets.py).

The stanzas are compared with the first annotation as first annotated:
stanzas.tsv with the label first given to the adjudicated stanzas
(adjudicated_stanzas.tsv). One-line stanzas are left out, as in the
evaluation. The sonnets are compared with sonnets.tsv.

For each, it gives the number of items, the observed agreement, Cohen's
kappa and a 95% interval for kappa from a bootstrap over poems (stanzas of a
poem tend to agree or disagree together, so poems, not stanzas, are
resampled).

Usage: python evaluate_agreement.py OUTPUT_DIR (from this folder)
Writes stanzas.tsv and sonnets.tsv (both labels per item) and summary.tsv.
"""

import argparse
import csv
import random
from collections import Counter
from pathlib import Path

HERE = Path(__file__).resolve().parent
SONNET_TYPES = {"soneto", "soneto_con_estrambote"}
BOOTSTRAP_SAMPLES = 2000
SEED = 2026


def read_tsv(path):
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle, delimiter="\t", quoting=csv.QUOTE_NONE))


def write_tsv(path, rows):
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, list(rows[0]), delimiter="\t", lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def kappa(pairs):
    """Cohen's kappa for a list of (label_a, label_b)."""
    n = len(pairs)
    observed = sum(a == b for a, b in pairs) / n
    first = Counter(a for a, _ in pairs)
    second = Counter(b for _, b in pairs)
    chance = sum(first[label] * second[label] for label in first) / n ** 2
    return (observed - chance) / (1 - chance) if chance < 1 else float("nan")


def bootstrap_interval(items):
    """95% interval of kappa, resampling poems. items: (poem, label_a, label_b)."""
    by_poem = {}
    for poem, a, b in items:
        by_poem.setdefault(poem, []).append((a, b))
    poems = list(by_poem)
    rng = random.Random(SEED)
    values = []
    for _ in range(BOOTSTRAP_SAMPLES):
        value = kappa([pair for poem in rng.choices(poems, k=len(poems)) for pair in by_poem[poem]])
        if value == value:  # not nan
            values.append(value)
    values.sort()
    return values[int(0.025 * len(values))], values[int(0.975 * len(values)) - 1]


def summarize(name, items):
    pairs = [(a, b) for _, a, b in items]
    low, high = bootstrap_interval(items)
    return {"comparison": name, "items": len(items), "poems": len({poem for poem, _, _ in items}),
            "agreement": round(sum(a == b for a, b in pairs) / len(pairs), 4),
            "kappa": round(kappa(pairs), 4), "kappa_95_low": round(low, 4), "kappa_95_high": round(high, 4)}


def first_stanza_labels():
    """lineID -> stanza label as first annotated."""
    first = {(row["workId"], row["stanzaNbr"]): row["first_label"]
             for row in read_tsv(HERE / "adjudicated_stanzas.tsv")}
    return {row["lineID"]: first.get((row["workId"], row["stanzaNbr"]), row["stanzaTypeNarrow"])
            for row in read_tsv(HERE / "stanzas.tsv")}


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("output_dir", type=Path)
    args = parser.parse_args()

    second = read_tsv(HERE / "second_annotation.tsv")
    first_by_line = first_stanza_labels()
    stanzas = {}
    for row in second:
        if row["task"] == "stanza":
            stanzas.setdefault((row["workId"], row["stanzaNbr"]), []).append(row)
    stanza_rows = [{"workId": work_id, "stanzaNbr": number, "first": first_by_line[lines[0]["lineID"]],
                    "second": lines[0]["stanzaTypeNarrow"]}
                   for (work_id, number), lines in stanzas.items() if len(lines) > 1]

    first_sonnets = {row["workId"]: row["stanzaTypeBroad"] for row in read_tsv(HERE / "sonnets.tsv")}
    second_sonnets = {row["workId"]: row["stanzaTypeBroad"] for row in second if row["task"] == "poem"}
    sonnet_rows = [{"workId": work_id, "first": first_sonnets[work_id], "second": label}
                   for work_id, label in second_sonnets.items()]

    summary = [
        summarize("stanza types", [(r["workId"], r["first"], r["second"]) for r in stanza_rows]),
        summarize("sonnets (sonnet or not)", [(r["workId"], r["first"] in SONNET_TYPES,
                                               r["second"] in SONNET_TYPES) for r in sonnet_rows]),
    ]
    args.output_dir.mkdir(parents=True, exist_ok=True)
    write_tsv(args.output_dir / "stanzas.tsv", stanza_rows)
    write_tsv(args.output_dir / "sonnets.tsv", sonnet_rows)
    write_tsv(args.output_dir / "summary.tsv", summary)
    for row in summary:
        print(f"{row['comparison']}: {row['items']} items in {row['poems']} poems, "
              f"agreement {row['agreement']}, kappa {row['kappa']} "
              f"[{row['kappa_95_low']}, {row['kappa_95_high']}]")


if __name__ == "__main__":
    main()
