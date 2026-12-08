#!/bin/bash
# Regenerate every number, table and figure of the paper from the saved outputs, CPU only, timed, and check that every
# committed file under results/ comes back byte for byte.
#
#   bash scripts/reproduce_final.sh          # about 5 min
#
# Run from the repository root, with the datasets in data/ as the README describes. Nothing here trains a model, uses a
# GPU, calls a hosted model or reads the network; docs/reproduction.md lists what does. Each step reads saved outputs
# of the upstream analyses (each has its own command in the README) and the saved predictions, including the hosted
# models' answers. The claim ledger (results/final/ledger.csv) is a saved input. A step's wall time and peak memory go
# to results/final/reproduce/timing.tsv.
set -euo pipefail
cd "$(dirname "$0")/.."
export USE_TF=0 HF_HUB_OFFLINE=1 PYTHONHASHSEED=0
OUT=results/final/reproduce
mkdir -p "$OUT"
TIMING="$OUT/timing.tsv"
printf "step\tcommand\twall_s\tpeak_kb\n" > "$TIMING.new"

step() {                       # step <name> <command...>: run it, time it, stop on failure
    local name=$1; shift
    local t0 t1 peak
    echo "== $name: $*"
    t0=$(date +%s.%N)
    /usr/bin/time -f "%M" -o "$OUT/.peak" "$@"
    t1=$(date +%s.%N)
    peak=$(cat "$OUT/.peak")
    printf "%s\t%s\t%s\t%s\n" "$name" "$*" "$(awk -v a="$t0" -v b="$t1" 'BEGIN {printf "%.1f", b - a}')" "$peak" \
        >> "$TIMING.new"
}

step brier_rule    python scripts/final_brier_rule.py
step rq2           python scripts/final_rq2.py
step mutation_public python scripts/mutation_public.py
step figures       python scripts/final_figures.py
step tables        python scripts/final_tables.py
step numbers       python scripts/final_numbers.py      # after tables: it reads tables.json
mv "$TIMING.new" "$TIMING"
rm -f "$OUT/.peak"

# ---- the check: every committed output under results/ unchanged and nothing new (the timing file excepted)
changed=$(git status --porcelain --untracked-files=all -- results ':!results/final/reproduce' | sed 's/^...//')
if [ -n "$changed" ]; then
    echo "== CHANGED (not byte-identical to the commit, or new):"
    echo "$changed"
    exit 1
fi
echo "== every file under results/ is byte-identical to the commit"
awk -F'\t' 'NR > 1 {s += $3} END {printf "== total %.1f s\n", s}' "$TIMING"
