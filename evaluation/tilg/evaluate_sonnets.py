"""Poem-level evaluation of the sonnet on the sonnet set from the TILG corpus.

The gold is the poem type annotated in sonnets.tsv (stanzaTypeBroad):
soneto, soneto_con_estrambote or no_type. A poem is a sonnet when its gold
is soneto or soneto_con_estrambote, and is predicted one when Gators' poem
type or subtype is one of them; the two kinds of sonnet are not told apart.
The poems in EXCLUDED are left out, with the reason, and so are the poems of
the stanza test sets (stanzas_info.tsv), so that no stanza counts in both the
stanza and the sonnet evaluation.

Gators types a poem from its stanza layout, so it can only find a sonnet
printed in four stanzas of 4, 4, 3 and 3 lines (5 stanzas with estrambote).
Recall is therefore reported on all gold sonnets and on those with that
layout.

Usage: python evaluate_sonnets.py sonnets.tsv stanzas_info.tsv RESULTS.tsv OUTPUT_DIR

Writes poems.tsv (one row per poem) and summary.tsv to OUTPUT_DIR.
"""

import argparse
import csv
from pathlib import Path

import pandas as pd

TSV_OPTIONS = {"sep": "\t", "quoting": csv.QUOTE_NONE}
SONNET_TYPES = {"soneto", "soneto_con_estrambote"}
# workId -> reason. Decided before scoring.
EXCLUDED = {
    "457": "transcription error in the source: the second line of the title is "
           "taken as a verse, and one verse is missing",
}
SONNET_LAYOUTS = {"4-4-3-3", "4-4-3-3-3"}


def poem_table(annotation, results, stanza_set_poems):
    """One row per poem: gold, prediction and stanza layout."""
    gold = annotation.groupby("workId", sort=False).agg(
        poem_xml_id=("source", "first"), author=("author", "first"),
        gold=("stanzaTypeBroad", "first"), comment=("comment", "first"))
    results = results.assign(poem_id=results["poem_id"].astype(str))
    layout = results.groupby("poem_id", sort=False)["stanza_n"].agg(
        lambda s: "-".join(str(n) for n in s.value_counts(sort=False)))
    predicted = results.groupby("poem_id", sort=False).agg(
        pred_type=("poem_type", "first"), pred_subtype=("poem_subtype", "first"),
        pred_score=("poem_type_score", "first"))
    poems = gold.join(predicted).join(layout.rename("layout"))
    poems["gold_sonnet"] = poems["gold"].isin(SONNET_TYPES)
    poems["pred_sonnet"] = poems["pred_type"].isin(SONNET_TYPES) | poems["pred_subtype"].isin(SONNET_TYPES)
    poems["sonnet_layout"] = poems["layout"].isin(SONNET_LAYOUTS)
    poems["excluded"] = poems.index.map(lambda work_id: EXCLUDED.get(work_id, ""))
    in_stanza_sets = (poems["excluded"] == "") & poems["poem_xml_id"].isin(stanza_set_poems)
    poems.loc[in_stanza_sets, "excluded"] = "in the stanza test sets"
    return poems


def ratio(numerator, denominator):
    return numerator / denominator if denominator else float("nan")


def main():
    parser = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    parser.add_argument("annotation", help="sonnets.tsv")
    parser.add_argument("stanzas_info", help="stanzas_info.tsv of the stanza test sets")
    parser.add_argument("results")
    parser.add_argument("output_dir")
    args = parser.parse_args()

    annotation = pd.read_csv(args.annotation, dtype=str, keep_default_na=False, **TSV_OPTIONS)
    results = pd.read_csv(args.results, dtype=str, keep_default_na=False, **TSV_OPTIONS)
    stanzas_info = pd.read_csv(args.stanzas_info, dtype=str, **TSV_OPTIONS)
    poems = poem_table(annotation, results, set(stanzas_info["poem_xml_id"]))
    scored = poems[poems["excluded"] == ""]

    tp = (scored["gold_sonnet"] & scored["pred_sonnet"]).sum()
    fp = (~scored["gold_sonnet"] & scored["pred_sonnet"]).sum()
    fn = (scored["gold_sonnet"] & ~scored["pred_sonnet"]).sum()
    laid_out = scored[scored["gold_sonnet"] & scored["sonnet_layout"]]
    summary = {
        "poems": len(poems), "excluded": len(poems) - len(scored), "scored": len(scored),
        "gold_sonnets": int(scored["gold_sonnet"].sum()), "predicted_sonnets": int(scored["pred_sonnet"].sum()),
        "tp": int(tp), "fp": int(fp), "fn": int(fn),
        "precision": ratio(tp, tp + fp), "recall": ratio(tp, tp + fn), "f1": ratio(2 * tp, 2 * tp + fp + fn),
        "gold_sonnets_4433": len(laid_out), "tp_4433": int(laid_out["pred_sonnet"].sum()),
        "recall_4433": ratio(laid_out["pred_sonnet"].sum(), len(laid_out)),
        "accuracy": ratio((scored["gold_sonnet"] == scored["pred_sonnet"]).sum(), len(scored)),
    }

    output_dir = Path(args.output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    poems.to_csv(output_dir / "poems.tsv", **TSV_OPTIONS)
    pd.DataFrame([summary]).to_csv(output_dir / "summary.tsv", index=False, float_format="%.4f", **TSV_OPTIONS)
    for key, value in summary.items():
        print(f"{key}\t{value:.4f}" if isinstance(value, float) else f"{key}\t{value}")
    errors = scored[scored["gold_sonnet"] != scored["pred_sonnet"]]
    print("\nErrors:")
    print(errors[["poem_xml_id", "gold", "pred_type", "pred_subtype", "layout"]].to_string())


if __name__ == "__main__":
    main()
