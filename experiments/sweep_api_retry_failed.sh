#!/usr/bin/env bash
# Follow-up to Runs 019-023: deepseek-v4-flash, five trials per task on the 14
# tasks that failed or errored in at least one mode, all five context modes.
# The provider is pinned to OpenRouter's DeepInfra fp8 endpoint with fallbacks
# off, so every call uses the same weights and quantization. Other settings
# match Runs 019-023.
#
# At most two runs at a time: two queues, each running its modes in order.
# Workspaces api-ws-rN have the same path length; each run is renamed to its
# final directory when it finishes.
#
# Key: OPENROUTER_API_KEY, or ~/.config/openrouter/api_key (chmod 600).
# SMOKE=1: task 6, one trial, full_history only. DRY_RUN=1 prints the plan.
set -u
cd "$(dirname "$0")/.." || exit 1
P=runs/analogcoder_pro
STAMP=${STAMP:-$(date +%Y%m%d-%H%M)}
KEY_FILE=${KEY_FILE:-$HOME/.config/openrouter/api_key}
if [ -z "${OPENROUTER_API_KEY:-}" ] && [ -r "$KEY_FILE" ]; then
  OPENROUTER_API_KEY=$(tr -d '[:space:]' < "$KEY_FILE")
fi
if [ -z "${OPENROUTER_API_KEY:-}" ]; then echo "OPENROUTER_API_KEY not set and $KEY_FILE missing"; exit 1; fi
export OPENROUTER_API_KEY

MODEL=deepseek/deepseek-v4-flash
PROVIDER=deepinfra/fp8
TAG=dsv4flash-deepinfra
TASKS=(2 10 11 12 13 16 17 18 22 23 24 25 27 28)
COMMON=(--backend openrouter --model "$MODEL" --provider "$PROVIDER" --no-vision
        --max-generations 3 --temperature 0.5 --seed 42 --max-tokens 196608
        --request-timeout 3600 --attempt-timeout 10800 --autofix on --lint gate)

run_one() {
  local ws=$1 mode=$2 kind=$3 trials=$4; shift 4
  local final=$P/api-$mode-$kind-af-gate-$TAG-$STAMP
  if [ -e "$ws" ] || [ -e "$final" ]; then echo "exists: $ws or $final, skipping"; return 1; fi
  if [ "${DRY_RUN:-0}" = 1 ]; then echo "would run: $mode trials=$trials tasks: $* -> $final"; return; fi
  echo "=== $mode start $(date +%H:%M:%S)"
  .venv/bin/python baselines/analogcoder_pro/run_local.py "${COMMON[@]}" \
    --trials "$trials" --context-mode "$mode" --tasks "$@" --out "$ws" > "$final.console.log" 2>&1
  local rc=$?
  if [ -e "$ws" ]; then mv "$ws" "$final"; fi
  echo "=== $mode exit=$rc $(date +%H:%M:%S) -> $final"
  grep -E "^Passed" "$final.console.log"
}

caffeinate -i -w $$ >/dev/null 2>&1 &
if [ "${SMOKE:-0}" = 1 ]; then
  run_one "$P/api-ws-r0" full_history smoke 1 6
  exit
fi
queue() {
  local slot=$1; shift
  for mode in "$@"; do run_one "$P/api-ws-r$slot" "$mode" fail14-x5 5 "${TASKS[@]}"; done
}
echo "stamp $STAMP"
queue 0 full_history structured_ledger llm_summary &
q0=$!
queue 1 structured_state latest_feedback &
q1=$!
wait "$q0" "$q1"
echo "all done $(date +%H:%M:%S)"
