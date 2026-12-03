#!/usr/bin/env bash
# Five trials per task for two more models (2026-12-03): GPT-6 Luna and Llama-3.3-70B,
# all 28 tasks, full_history vs structured_state, so they get confidence intervals like
# qwen3.5-9b. Settings follow the earlier one-trial runs (Runs 024-028, 2026-11-23 sweep)
# except the output cap: 16,384 tokens for both models (GPT-6 Luna had looped to 64k).
# Three generations, temperature 0.5, seed 42, auto-fix on, lint gate, vision and thinking
# off, --transient-retries 8.
#   CODE=<dir>  launcher checkout (a git worktree pinned to a commit); outputs go to this repo
#   WHICH=luna|llama|both (default both); DRY_RUN=1 prints the plan
set -u
REPO=$(cd "$(dirname "$0")/.." && pwd)
CODE=${CODE:-$REPO}
cd "$REPO"
P=$REPO/runs/analogcoder_pro
STAMP=${STAMP:-$(date +%Y%m%d-%H%M)}
WHICH=${WHICH:-both}
if [ "${DRY_RUN:-0}" != 1 ]; then
  OPENROUTER_API_KEY=$(tr -d '[:space:]' < ~/.config/openrouter/api_key) || exit 1
  export OPENROUTER_API_KEY
  caffeinate -i -w $$ >/dev/null 2>&1 &
fi
BASE=(--backend openrouter --no-vision --max-generations 3 --temperature 0.5 --seed 42 --max-tokens 16384
      --request-timeout 3600 --attempt-timeout 10800 --transient-retries 8 --autofix on --lint gate --trials 5)
ALL="1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16 17 18 19 20 21 22 23 24 25 26 27 28"
SHARDS=("1 5 9 10 15 17 24" "2 6 11 13 16 19 25" "3 7 12 18 20 21 27" "4 8 14 22 23 26 28")
pids=()
n=0
launch() {  # tag model provider kind tasks mode
  local tag=$1 model=$2 provider=$3 kind=$4 tasks=$5 mode=$6
  local ws=$P/api-m-ws-$tag-$(printf %02d $n); n=$((n+1))
  local final=$P/api-$mode-$kind-af-gate-$tag-$STAMP
  if [ -e "$ws" ] || [ -e "$final" ]; then echo "exists: $ws or $final"; exit 1; fi
  local prov=(); [ -n "$provider" ] && prov=(--provider "$provider")
  if [ "${DRY_RUN:-0}" = 1 ]; then echo "would run: $model $mode tasks $tasks -> $final"; return; fi
  (
    # shellcheck disable=SC2086
    "$REPO/.venv/bin/python" "$CODE/baselines/analogcoder_pro/run_local.py" "${BASE[@]}" --model "$model" \
      ${prov[@]+"${prov[@]}"} --tasks $tasks --context-mode "$mode" --out "$ws" > "$final.console.log" 2>&1
    rc=$?
    [ -e "$ws" ] && mv "$ws" "$final"
    echo "=== $tag $mode $kind exit=$rc $(date +%H:%M:%S) $(grep -E '^Passed' "$final.console.log")"
  ) &
  pids+=($!)
  sleep 2
}
echo "stamp $STAMP which $WHICH"
for mode in full_history structured_state; do
  if [ "$WHICH" = luna ] || [ "$WHICH" = both ]; then
    launch gpt6luna openai/gpt-6-luna "" all-x5 "$ALL" "$mode"
  fi
  if [ "$WHICH" = llama ] || [ "$WHICH" = both ]; then
    for s in "${!SHARDS[@]}"; do
      launch llama33-70b meta-llama/llama-3.3-70b-instruct deepinfra/turbo "all-x5-s$s" "${SHARDS[$s]}" "$mode"
    done
  fi
done
if [ ${#pids[@]} -gt 0 ]; then wait "${pids[@]}"; fi
echo "all done $(date +%H:%M:%S)"
