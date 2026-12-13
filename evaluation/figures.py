"""Print the evaluation figures of docs/EVALUATION.md from the summary files.

Reads the summary.tsv files written by run_all.sh (open set) and
tilg/run_tilg.sh (TILG sets) and prints one table: rhyme and stanza type
results on the open set in its three settings, and stanza type
accuracy (no minimum score, 0.4 and 0.75) on the TILG sets, with the sonnet
results and the inter-annotator agreement. Missing summaries (for example the held-out run outside a git clone)
are reported as such.

Usage: python figures.py
"""

import csv
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
TSV_OPTIONS = {"sep": "\t", "quoting": csv.QUOTE_NONE}
TILG_SETS = {
    "open": "Open set, corpus scoring rules",
    "corpus_estimate": "TILG sample, corpus estimate",
    "sample": "TILG sample, all",
    "sample_low": "TILG sample, low confidence",
    "sample_mid": "TILG sample, mid confidence",
    "sample_high": "TILG sample, high confidence",
    "sample_blind": "TILG sample, annotated blind",
    "sample_pre_annotated": "TILG sample, pre-annotated",
    "targeted": "TILG targeted",
    "rare": "TILG rare",
}


def read_summary(path):
    if not path.exists():
        print(f"(missing: {path.relative_to(HERE)})")
        return None
    return pd.read_csv(path, **TSV_OPTIONS)


def percent(value):
    return f"{100 * value:.1f}%"


def test_corpus():
    print("Open set (evaluate.py)\n")
    print("| Setting | Rhyme P | Rhyme R | Rhyme F1, all pairs | Rhyme F1, mean per poem | Stanza type accuracy |")
    print("|---|---|---|---|---|---|")
    for setting in ("gold_meter", "end_to_end", "no_gama"):
        summary = read_summary(HERE / "results" / setting / "summary.tsv")
        if summary is None:
            continue
        row = summary.iloc[0]
        accuracy = row.stanzas_correct / row.stanzas
        print(f"| `{setting}` | {100 * row.precision:.2f}% | {100 * row.recall:.2f}% | {100 * row.f1:.2f}% "
              f"| {100 * row.macro_f1:.2f}% | {100 * accuracy:.2f}% "
              f"({int(row.stanzas_correct)} of {int(row.stanzas)}) |")


def stanza_sets(name, title):
    summary = read_summary(HERE / "tilg/results" / name / "summary.tsv")
    if summary is None:
        return
    print(f"\n{title} (tilg/evaluate_stanzas.py)\n")
    print("| Set | Stanzas | No min. score | Min. score 0.4 | Min. score 0.75 |")
    print("|---|---|---|---|---|")
    for set_name, label in TILG_SETS.items():
        rows = summary[summary["set"] == set_name].sort_values("min_score")
        if rows.empty:
            continue
        # Accuracy from the counts where there are counts (summary.tsv rounds it).
        cells = [percent(r.accuracy) if pd.isna(r.correct)
                 else f"{percent(r.correct / r.stanzas)} ({int(r.correct)})"
                 for r in rows.itertuples()]
        print(f"| {label} | {int(rows.iloc[0].stanzas)} | " + " | ".join(cells) + " |")


def sonnets():
    summary = read_summary(HERE / "tilg/results/sonnets/summary.tsv")
    if summary is None:
        return
    row = summary.iloc[0].to_dict()
    print("\nTILG sonnets, poem level (tilg/evaluate_sonnets.py)\n")
    print("| Poems scored | Gold sonnets | Predicted | Correct | Precision | Recall | F1 |")
    print("|---|---|---|---|---|---|---|")
    print(f"| {int(row['scored'])} | {int(row['gold_sonnets'])} | {int(row['predicted_sonnets'])} "
          f"| {int(row['tp'])} | {percent(row['precision'])} | {percent(row['recall'])} | {percent(row['f1'])} |")


def agreement():
    summary = read_summary(HERE / "tilg/results/agreement/summary.tsv")
    if summary is None:
        return
    print("\nInter-annotator agreement, TILG sets (tilg/evaluate_agreement.py)\n")
    print("| Comparison | Items | Poems | Agreement | Cohen's kappa | 95% interval |")
    print("|---|---|---|---|---|---|")
    for row in summary.to_dict("records"):
        print(f"| {row['comparison']} | {row['items']} | {row['poems']} | {percent(row['agreement'])} "
              f"| {row['kappa']:.2f} | {row['kappa_95_low']:.2f}-{row['kappa_95_high']:.2f} |")


def main():
    test_corpus()
    stanza_sets("stanzas", "Stanza type accuracy, current version")
    stanza_sets("held_out", "Stanza type accuracy, version 1.0.0 on the labels as first annotated")
    sonnets()
    agreement()


if __name__ == "__main__":
    main()
