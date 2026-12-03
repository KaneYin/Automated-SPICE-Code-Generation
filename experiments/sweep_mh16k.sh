#!/usr/bin/env bash
# 16k-output-cap sweep: baseline rerun of capped tasks (+ controls 10, 15), then
# four context modes on all Medium/Hard tasks. Every run uses the same workspace
# path, so traceback paths in feedback are identical across modes; each run is
# renamed to its final directory when it finishes.
set -u
cd "$(dirname "$0")/.." || exit 1
P=runs/analogcoder_pro
WS=$P/hf-modes-workspace
STAMP=${STAMP:-$(date +%Y%m%d-%H%M)}
COMMON=(--model qwen3.5:9b --trials 1 --max-generations 3 --temperature 0.5 --seed 42
        --context 65536 --max-tokens 16384 --request-timeout 1800 --attempt-timeout 5400
        --autofix on --lint gate)
ALL=(9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28)
RERUN=(9 10 13 15 16 17 18 19 20 21 22 23 26 27 28)
echo "stamp $STAMP"

run_mode() {
  local mode=$1 kind=$2; shift 2
  local final=$P/mh16k-$mode-$kind-af-gate-qwen35-9b-$STAMP
  if [ -e "$WS" ]; then echo "workspace exists, stopping"; exit 1; fi
  if [ "${DRY_RUN:-0}" = 1 ]; then echo "would run: $mode $kind tasks: $* -> $final"; return; fi
  echo "=== $mode ($kind) start $(date +%H:%M:%S)"
  caffeinate -i .venv/bin/python baselines/analogcoder_pro/run_local.py "${COMMON[@]}" \
    --tasks "$@" --context-mode "$mode" --out "$WS" > "$final.console.log" 2>&1
  local rc=$?
  if [ -e "$WS" ]; then mv "$WS" "$final"; fi
  echo "=== $mode exit=$rc $(date +%H:%M:%S) -> $final"
  grep -E "^Passed|WARNING" "$final.console.log"
}

run_mode full_history capped-rerun "${RERUN[@]}"
run_mode structured_state all "${ALL[@]}"
run_mode structured_ledger all "${ALL[@]}"
run_mode latest_feedback all "${ALL[@]}"
run_mode llm_summary all "${ALL[@]}"
