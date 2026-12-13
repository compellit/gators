"""Stanza-type accuracy on the stanza test sets from the TILG corpus.

Scores the gators-verse output for stanzas.tsv (prepared with
evaluation/prepare.py) against its gold stanza types. The sets are given by
the bin column of stanzas_info.tsv: TILG sample (bins low, mid and high),
TILG targeted (targeted) and TILG rare (rare).

Scoring rules (see docs/EVALUATION.md, "Scoring"):

- stanzas whose gold type is "none" or empty, and stanzas of one line, are
  not scored;
- at a minimum score, the prediction is the stanza type and subtype whose
  scores reach it; a stanza left with neither, including a stanza for which
  Gators outputs no type, is predicted "no_type";
- a stanza is correct when its gold type is among the predicted labels.

The corpus estimate weights the accuracy of each confidence bin by that bin's
share of the stanzas of the corpus poems the sample was drawn from
(BIN_STANZAS).

With --first-labels, the 27 stanzas adjudicated after the inter-annotator
study (adjudicated_stanzas.tsv) are scored against their label as first
annotated instead: these are the labels Gators 1.0.0, released before the
sample was annotated, is scored against for the held-out figure.

With --test-results, the open set (the end_to_end output of
evaluation/run_all.sh) is also scored with these rules, and the stanza-type
coverage of all sets together is counted.

Usage: python evaluate_stanzas.py RESULTS.tsv stanzas_info.tsv OUTPUT_DIR
       [--first-labels adjudicated_stanzas.tsv] [--test-results RESULTS.tsv]

Writes to OUTPUT_DIR:

- stanzas.tsv: one row per scored stanza, with its set and whether it is
  correct at each minimum score;
- summary.tsv: stanzas, correct stanzas and accuracy per set and minimum
  score, and the corpus estimate;
- per_type.tsv: gold, predicted and correct stanzas per type in TILG
  sample, with no minimum score;
- coverage.tsv (with --test-results): gold stanzas per type over the open
  set and TILG sample, targeted and rare.
"""

import argparse
import csv
import json
import unicodedata
from pathlib import Path

import pandas as pd

TSV_OPTIONS = {"sep": "\t", "quoting": csv.QUOTE_NONE}
MIN_SCORES = (0.0, 0.4, 0.75)
NOT_ANNOTATED = {"", "none"}
SAMPLE_BINS = ("low", "mid", "high")
# Stanzas in each confidence bin among the corpus poems the sample was drawn
# from (4 to 80 lines, entirely in Galician, less than 30% of their lines in
# the open set, with a stanza type score from an earlier version of
# Gators), counted on the corpus table the sample was drawn from.
BIN_STANZAS = {"low": 1277, "mid": 2038, "high": 5400}
STANZA_PATTERNS = Path(__file__).resolve().parents[2] / "src/gators_verse/data/stanza_patterns.json"


def read_results(path):
    return pd.read_csv(path, keep_default_na=False, na_values=[""], **TSV_OPTIONS)


def stanza_table(results):
    """One row per scored stanza of a gators-verse output with gold_stanza_type."""
    rows = []
    for (poem_id, stanza_n), stanza in results.groupby(["poem_id", "stanza_n"], sort=False):
        first = stanza.iloc[0]
        gold = "" if pd.isna(first["gold_stanza_type"]) else str(first["gold_stanza_type"]).strip()
        if gold in NOT_ANNOTATED or len(stanza) < 2:
            continue
        rows.append({
            "poem_id": str(poem_id), "stanza_n": stanza_n, "lines": len(stanza), "gold": gold,
            "type": first["stanza_type"], "type_score": first["stanza_type_score"],
            "subtype": first["stanza_subtype"], "subtype_score": first["stanza_subtype_score"],
        })
    stanzas = pd.DataFrame(rows)
    for min_score in MIN_SCORES:
        stanzas[f"correct_{min_score}"] = stanzas.apply(
            lambda row: int(row["gold"] in predicted_labels(row, min_score)), axis=1)
    return stanzas


def predicted_labels(row, min_score):
    labels = set()
    for label, score in ((row["type"], row["type_score"]), (row["subtype"], row["subtype_score"])):
        if pd.notna(label) and pd.notna(score) and float(score) >= min_score:
            labels.add(label)
    return labels or {"no_type"}


def use_first_labels(results, path):
    """Replace the gold type of the adjudicated stanzas by their label as first annotated."""
    adjudicated = pd.read_csv(path, dtype=str, **TSV_OPTIONS)
    first = {(row.workId, row.stanzaNbr): row.first_label for row in adjudicated.itertuples()}
    keys = list(zip(results["poem_id"].astype(str), results["stanza_n"].astype(str)))
    results = results.copy()
    results["gold_stanza_type"] = [first.get(key, gold) for key, gold in zip(keys, results["gold_stanza_type"])]
    return results


def summary_rows(name, stanzas):
    rows = []
    for min_score in MIN_SCORES:
        correct = stanzas[f"correct_{min_score}"]
        rows.append({"set": name, "min_score": min_score, "stanzas": len(stanzas),
                     "correct": int(correct.sum()), "accuracy": correct.mean()})
    return rows


def corpus_estimate(sample):
    total = sum(BIN_STANZAS.values())
    rows = []
    for min_score in MIN_SCORES:
        correct = sample[f"correct_{min_score}"]
        estimate = sum(BIN_STANZAS[b] / total * correct[sample["set"] == f"sample_{b}"].mean()
                       for b in SAMPLE_BINS)
        rows.append({"set": "corpus_estimate", "min_score": min_score, "stanzas": len(sample),
                     "correct": "", "accuracy": estimate})
    return rows


def sort_key(label):
    plain = unicodedata.normalize("NFD", label).encode("ascii", "ignore").decode()
    return (label == "no_type", plain)


def ratio(numerator, denominator):
    return numerator / denominator if denominator else float("nan")


def per_type(stanzas):
    """Gold, predicted and correct stanzas per type, with no minimum score.

    A correct prediction counts under the gold label it matches (type or
    subtype); a wrong one under the most specific label Gators gives.
    """
    correct = stanzas["correct_0.0"] == 1
    predicted = stanzas["subtype"].fillna(stanzas["type"]).fillna("no_type")
    predicted.loc[correct] = stanzas.loc[correct, "gold"]
    rows = []
    for label in sorted(set(stanzas["gold"]) | set(predicted), key=sort_key):
        n_gold = int((stanzas["gold"] == label).sum())
        n_predicted = int((predicted == label).sum())
        n_correct = int((correct & (stanzas["gold"] == label)).sum())
        precision, recall = ratio(n_correct, n_predicted), ratio(n_correct, n_gold)
        rows.append({"type": label, "gold": n_gold, "predicted": n_predicted, "correct": n_correct,
                     "precision": precision, "recall": recall,
                     "f1": ratio(2 * precision * recall, precision + recall)})
    return pd.DataFrame(rows)


def coverage(stanzas):
    """Gold stanzas per stanza type of Gators' inventory, over all scored stanzas but no_type."""
    inventory = sorted({entry["stanza_type"] for entry in json.loads(STANZA_PATTERNS.read_text())},
                       key=sort_key)
    counts = stanzas.groupby(["gold", "set_group"]).size().unstack(fill_value=0)
    table = pd.DataFrame(index=pd.Index(inventory, name="type"))
    for group in ("open", "sample", "targeted", "rare"):
        table[group] = counts[group].reindex(inventory, fill_value=0) if group in counts else 0
    table["all"] = table.sum(axis=1)
    return table


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("results")
    parser.add_argument("stanzas_info")
    parser.add_argument("output_dir")
    parser.add_argument("--first-labels", help="adjudicated_stanzas.tsv: score the labels as first annotated")
    parser.add_argument("--test-results", help="gators-verse output for the open set")
    args = parser.parse_args()

    results = read_results(args.results)
    if args.first_labels:
        results = use_first_labels(results, args.first_labels)
    info = pd.read_csv(args.stanzas_info, dtype=str, **TSV_OPTIONS).set_index("workId")
    stanzas = stanza_table(results)
    bins = stanzas["poem_id"].map(info["bin"])
    stanzas["set_group"] = bins.where(~bins.isin(SAMPLE_BINS), "sample")
    stanzas["set"] = bins.where(~bins.isin(SAMPLE_BINS), "sample_" + bins)
    stanzas["blind"] = stanzas["poem_id"].map(info["blind"]) == "True"

    sample = stanzas[stanzas["set_group"] == "sample"]
    rows = summary_rows("sample", sample)
    for name in SAMPLE_BINS:
        rows += summary_rows(f"sample_{name}", sample[sample["set"] == f"sample_{name}"])
    rows += summary_rows("sample_blind", sample[sample["blind"]])
    rows += summary_rows("sample_pre_annotated", sample[~sample["blind"]])
    rows += corpus_estimate(sample)
    for name in ("targeted", "rare"):
        rows += summary_rows(name, stanzas[stanzas["set_group"] == name])

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    if args.test_results:
        test = stanza_table(read_results(args.test_results))
        test["set_group"] = test["set"] = "open"
        rows = summary_rows("open", test) + rows
        coverage_table = coverage(pd.concat([test, stanzas])[lambda s: s["gold"] != "no_type"])
        coverage_table.to_csv(output_dir / "coverage.tsv", **TSV_OPTIONS)
        covered = coverage_table["all"]
        print(f"Coverage: {(covered > 0).sum()} of {len(covered)} stanza types, "
              f"{(covered >= 5).sum()} with five or more gold stanzas")

    stanzas.to_csv(output_dir / "stanzas.tsv", index=False, **TSV_OPTIONS)
    summary = pd.DataFrame(rows)
    summary.to_csv(output_dir / "summary.tsv", index=False, float_format="%.4f", **TSV_OPTIONS)
    per_type(sample).to_csv(output_dir / "per_type.tsv", index=False, float_format="%.4f", **TSV_OPTIONS)
    print(summary.to_string(index=False, float_format=lambda x: f"{x:.4f}"))


if __name__ == "__main__":
    main()
