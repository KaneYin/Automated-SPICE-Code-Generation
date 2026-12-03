#!/usr/bin/env bash
# Plan-restoring ablation (2026-12-03). Tests the hypothesis from Runs 029-033 that
# structured_state repairs less often for DeepSeek because it drops the model's own
# design plan and the upstream "explain each change" step. The new mode
# structured_plan restores both on top of structured_state.
#
#   WHICH=ds    deepseek-v4-flash on the 14 hard tasks x 5 (settings of Runs 029-033):
#               full_history and structured_state rerun as same-day controls, plus structured_plan
#   WHICH=ds2   same DeepSeek setup, mechanism ablation: latest_feedback (control),
#               state_raw_feedback, latest_feedback_flat
#   WHICH=ds3   same DeepSeek setup, pre-registered turn-structure test: structured_turn,
#               structured_turn_code
#   WHICH=ds5   same DeepSeek setup with a five-generation budget (MAXGEN=5): full_history,
#               structured_state
#   WHICH=dseasy  same DeepSeek setup on the other 14 tasks (Runs 057-058), so DeepSeek covers
#               all 28 tasks: full_history, structured_state
#   WHICH=qwen  qwen3.5-9b on all 28 tasks x 5 (settings of Runs 034-038):
#               full_history control plus structured_plan, four task shards per mode
#   QWEN_PROVIDER=deepinfra/bf16/priority  same bf16 weights on DeepInfra's priority tier
#               (used 2026-12-03 when the standard tier returned HTTP 429 engine_overloaded)
#   CODE=<dir>  run the launcher from another checkout (e.g. a git worktree pinned to a commit);
#               outputs still go to this repository's runs/analogcoder_pro
#   SMOKE=1     task 24, one trial, structured_plan only (forces repairs)
#   DRY_RUN=1   print the plan
set -u
REPO=$(cd "$(dirname "$0")/.." && pwd)
CODE=${CODE:-$REPO}
cd "$REPO"
P=$REPO/runs/analogcoder_pro
STAMP=${STAMP:-$(date +%Y%m%d-%H%M)}
WHICH=${WHICH:-ds}
if [ "${DRY_RUN:-0}" != 1 ]; then
  OPENROUTER_API_KEY=$(tr -d '[:space:]' < ~/.config/openrouter/api_key) || exit 1
  export OPENROUTER_API_KEY
  caffeinate -i -w $$ >/dev/null 2>&1 &
fi

MAXGEN=${MAXGEN:-3}
if [ "$WHICH" = ds ] || [ "$WHICH" = ds2 ] || [ "$WHICH" = ds3 ] || [ "$WHICH" = ds5 ] || [ "$WHICH" = dseasy ]; then
  TAG=dsv4flash-deepinfra; KIND=fail14-x5; TRIALS=5
  MODES=(full_history structured_state structured_plan)
  [ "$WHICH" = ds2 ] && MODES=(latest_feedback state_raw_feedback latest_feedback_flat)
  [ "$WHICH" = ds3 ] && MODES=(structured_turn structured_turn_code)
  if [ "$WHICH" = ds5 ]; then MODES=(full_history structured_state); MAXGEN=5; KIND=fail14-x5-g5; fi
  SHARDS=("2 10 11 12 13 16 17 18 22 23 24 25 27 28")
  if [ "$WHICH" = dseasy ]; then MODES=(full_history structured_state); KIND=easy14-x5
    SHARDS=("1 3 4 5 6 7 8 9 14 15 19 20 21 26"); fi
  COMMON=(--backend openrouter --model deepseek/deepseek-v4-flash --provider deepinfra/fp8 --no-vision
          --max-generations "$MAXGEN" --temperature 0.5 --seed 42 --max-tokens 196608
          --request-timeout 3600 --attempt-timeout 10800 --transient-retries 8 --autofix on --lint gate)
else
  TAG=qwen35-9b-deepinfra; KIND=all-x5; TRIALS=5
  MODES=(full_history structured_plan)
  SHARDS=("1 5 9 10 15 17 24" "2 6 11 13 16 19 25" "3 7 12 18 20 21 27" "4 8 14 22 23 26 28")
  COMMON=(--backend openrouter --model qwen/qwen3.5-9b --provider "${QWEN_PROVIDER:-deepinfra/bf16}"
          --max-generations 3 --temperature 0.5 --seed 42
          --top-p 0.95 --top-k 20 --presence-penalty 1.5 --max-tokens 16384
          --request-timeout 3600 --attempt-timeout 10800 --transient-retries 8 --autofix on --lint gate)
fi
if [ "${SMOKE:-0}" = 1 ]; then MODES=(structured_plan); SHARDS=("24"); TRIALS=1; KIND=smoke; fi

echo "stamp $STAMP which $WHICH"
pids=()
n=0
for mode in "${MODES[@]}"; do
  for s in "${!SHARDS[@]}"; do
    # Same-length workspace paths, so run paths in feedback differ by one digit only.
    ws=$P/api-p-ws-$WHICH-$(printf %02d $n); n=$((n+1))
    suffix=""; [ ${#SHARDS[@]} -gt 1 ] && suffix="-s$s"
    final=$P/api-$mode-$KIND$suffix-af-gate-$TAG-$STAMP
    if [ -e "$ws" ] || [ -e "$final" ]; then echo "exists: $ws or $final"; exit 1; fi
    if [ "${DRY_RUN:-0}" = 1 ]; then echo "would run: $mode tasks ${SHARDS[$s]} -> $final"; continue; fi
    (
      # shellcheck disable=SC2086
      "$REPO/.venv/bin/python" "$CODE/baselines/analogcoder_pro/run_local.py" "${COMMON[@]}" --trials "$TRIALS" \
        --tasks ${SHARDS[$s]} --context-mode "$mode" --out "$ws" > "$final.console.log" 2>&1
      rc=$?
      [ -e "$ws" ] && mv "$ws" "$final"
      echo "=== $mode$suffix exit=$rc $(date +%H:%M:%S) $(grep -E '^Passed' "$final.console.log")"
    ) &
    pids+=($!)
    sleep 2
  done
done
if [ ${#pids[@]} -gt 0 ]; then wait "${pids[@]}"; fi
echo "all done $(date +%H:%M:%S)"
