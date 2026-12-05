#!/usr/bin/env bash
# Stage 4 of the harness-lookup study (pre-registered in research/api_lookup/stage4/PROTOCOL.md).
# Filter tasks 10-13 x 10 trials, arms full_history / structured_state / structured_lookup,
# for qwen3.5-9B and Llama-3.3-70B (concurrently), then GPT-6 Luna (one arm at a time).
#   WHICH=qwen|llama|luna|all (default all)   DRY_RUN=1 prints the plan
set -u
REPO=$(cd "$(dirname "$0")/.." && pwd)
cd "$REPO"
P=$REPO/runs/analogcoder_pro
STAMP=${STAMP:-$(date +%Y%m%d-%H%M)}
WHICH=${WHICH:-all}
if [ "${DRY_RUN:-0}" != 1 ]; then
  OPENROUTER_API_KEY=$(tr -d '[:space:]' < ~/.config/openrouter/api_key) || exit 1
  export OPENROUTER_API_KEY
  caffeinate -i -w $$ >/dev/null 2>&1 &
fi
MODES=(full_history structured_state structured_lookup)
BASE=(--backend openrouter --no-vision --max-generations 3 --temperature 0.5 --seed 42 --max-tokens 16384
      --request-timeout 3600 --attempt-timeout 10800 --transient-retries 8 --autofix on --lint gate
      --trials 10 --tasks 10 11 12 13)
echo "stamp $STAMP which $WHICH"
run_one() {  # tag mode extra-args...
  local tag=$1 mode=$2; shift 2
  local ws=$P/api-l4-ws-$tag-$mode
  local final=$P/api-$mode-h4A-x10-af-gate-$tag-$STAMP
  if [ -e "$ws" ] || [ -e "$final" ]; then echo "exists: $ws or $final"; return 1; fi
  if [ "${DRY_RUN:-0}" = 1 ]; then echo "would run: $tag $mode $* -> $final"; return 0; fi
  "$REPO/.venv/bin/python" "$REPO/baselines/analogcoder_pro/run_local.py" "${BASE[@]}" "$@" \
    --context-mode "$mode" --out "$ws" > "$final.console.log" 2>&1
  local rc=$?
  [ -e "$ws" ] && mv "$ws" "$final"
  echo "=== $tag $mode exit=$rc $(date +%H:%M:%S) $(grep -E '^Passed' "$final.console.log")"
}
QWEN=(--model qwen/qwen3.5-9b --provider deepinfra/bf16 --top-p 0.95 --top-k 20 --presence-penalty 1.5)
LLAMA=(--model meta-llama/llama-3.3-70b-instruct --provider deepinfra/turbo)
LUNA=(--model openai/gpt-6-luna)
pids=()
for mode in "${MODES[@]}"; do
  if [ "$WHICH" = qwen ] || [ "$WHICH" = all ]; then run_one qwen35-9b-deepinfra "$mode" "${QWEN[@]}" & pids+=($!); sleep 1; fi
  if [ "$WHICH" = llama ] || [ "$WHICH" = all ]; then run_one llama33-70b "$mode" "${LLAMA[@]}" & pids+=($!); sleep 1; fi
done
for pid in ${pids[@]+"${pids[@]}"}; do wait "$pid"; done
if [ "$WHICH" = luna ] || [ "$WHICH" = all ]; then
  for mode in "${MODES[@]}"; do run_one gpt6luna "$mode" "${LUNA[@]}"; done
fi
echo "all done $(date +%H:%M:%S)"
