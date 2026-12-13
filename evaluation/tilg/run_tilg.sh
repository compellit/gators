#!/usr/bin/env bash
# Rerun the evaluation on the stanza test sets and the sonnet set from the
# TILG corpus, with Gators end to end (gama-verse normalization and meter):
#   stanzas   TILG sample (corpus estimate), TILG targeted and TILG rare
#   sonnets   TILG sonnets: poem-level sonnet detection
#   agreement the second annotation against the first (no Gators run)
#   held_out  TILG sample with Gators 1.0.0 (git tag v1.0.0, run from a
#             temporary worktree) on the labels as first annotated; skipped
#             outside a git clone with the tag
# The open set is scored with the same rules from
# ../results/end_to_end/results.tsv (written by ../run_all.sh), if present.
# Needs gators-verse installed with the gama extra, and gama-verse's data files.
set -euo pipefail
cd "$(dirname "$0")"

prepare() {  # annotation.tsv output_dir
    python ../prepare.py "$1" "$2/input"
    # The TILG sets have no gold meter: only the input without meter is used.
    rm "$2/input/input_gold_meter.tsv"
}

test_results=()
if [[ -f ../results/end_to_end/results.tsv ]]; then
    test_results=(--test-results ../results/end_to_end/results.tsv)
fi

prepare stanzas.tsv results/stanzas
gators-verse results/stanzas/input/input_no_meter.tsv -o results/stanzas/results.tsv
echo "== stanzas"
python evaluate_stanzas.py results/stanzas/results.tsv stanzas_info.tsv results/stanzas "${test_results[@]}"

prepare sonnets.tsv results/sonnets
gators-verse results/sonnets/input/input_no_meter.tsv -o results/sonnets/results.tsv
echo "== sonnets"
python evaluate_sonnets.py sonnets.tsv stanzas_info.tsv results/sonnets/results.tsv results/sonnets

echo "== agreement"
python evaluate_agreement.py results/agreement

if ! git rev-parse -q --verify "v1.0.0^{commit}" > /dev/null 2>&1; then
    echo "== held_out: skipped (no git tag v1.0.0)"
    exit 0
fi
worktree=$(mktemp -d)
trap 'git worktree remove --force "$worktree"' EXIT
git worktree add --detach -q "$worktree" v1.0.0
mkdir -p results/held_out
PYTHONPATH="$worktree/src" python -c "from gators_verse.cli import main; main()" \
    results/stanzas/input/input_no_meter.tsv -o results/held_out/results.tsv
echo "== held_out"
python evaluate_stanzas.py results/held_out/results.tsv stanzas_info.tsv results/held_out \
    --first-labels adjudicated_stanzas.tsv
