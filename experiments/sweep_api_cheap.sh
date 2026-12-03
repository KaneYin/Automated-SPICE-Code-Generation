#!/usr/bin/env bash
# Pass@1 sweep of two cheap OpenRouter models x five context modes on tasks 1-28.
# Auto-fix on, lint gate, 3 generations (initial + 2 repairs), output cap set to
# half of each model's provider maximum. Vision off for both
# models because deepseek-v4-flash has no image input.
#
# The 10 runs go in parallel, each in its own workspace api-ws-N (same path
# length, so traceback text in repair feedback has the same token count);
# each is renamed to its final directory when it finishes.
#
# Key: export OPENROUTER_API_KEY, or store it in ~/.config/openrouter/api_key (chmod 600).
# SMOKE=1 runs task 6 in full_history mode once per model only. DRY_RUN=1 prints the plan.
# ONLY=<tag> runs one model; SEQUENTIAL=1 runs its modes one after another.
# A new OpenRouter account hit HTTP 429 (limit_source openrouter_new_account)
# with five concurrent gpt-6-luna runs on 2026-11-18, so that model reran with
# ONLY=gpt6luna SEQUENTIAL=1.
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

# model id | short tag | output cap = half the max completion tokens advertised
# on OpenRouter on 2026-11-18 (393216 and 128000)
MODELS=("deepseek/deepseek-v4-flash|dsv4flash|196608"
        "openai/gpt-6-luna|gpt6luna|64000")
MODES=(full_history structured_state structured_ledger latest_feedback llm_summary)
COMMON=(--backend openrouter --no-vision --trials 1 --max-generations 3
        --temperature 0.5 --seed 42 --request-timeout 3600 --attempt-timeout 10800
        --autofix on --lint gate)

run_one() {
  local ws=$1 model=$2 tag=$3 cap=$4 mode=$5 kind=$6; shift 6
  local final=$P/api-$mode-$kind-af-gate-$tag-$STAMP
  if [ -e "$ws" ] || [ -e "$final" ]; then echo "exists: $ws or $final, skipping"; return 1; fi
  if [ "${DRY_RUN:-0}" = 1 ]; then echo "would run: $model $mode cap=$cap tasks: $* -> $final"; return; fi
  echo "=== $tag $mode start $(date +%H:%M:%S)"
  .venv/bin/python baselines/analogcoder_pro/run_local.py "${COMMON[@]}" \
    --model "$model" --max-tokens "$cap" --context-mode "$mode" --tasks "$@" \
    --out "$ws" > "$final.console.log" 2>&1
  local rc=$?
  if [ -e "$ws" ]; then mv "$ws" "$final"; fi
  echo "=== $tag $mode exit=$rc $(date +%H:%M:%S) -> $final"
  grep -E "^Passed|WARNING|HTTP" "$final.console.log" | head -5
}

caffeinate -i -w $$ >/dev/null 2>&1 &
i=0
pids=()
for entry in "${MODELS[@]}"; do
  IFS='|' read -r model tag cap <<< "$entry"
  if [ "${SMOKE:-0}" = 1 ]; then
    run_one "$P/api-ws-$i" "$model" "$tag" "$cap" full_history smoke 6 &
    pids+=($!); i=$((i + 1))
    continue
  fi
  for mode in "${MODES[@]}"; do
    if [ -n "${ONLY:-}" ] && [ "$ONLY" != "$tag" ]; then i=$((i + 1)); continue; fi
    if [ "${SEQUENTIAL:-0}" = 1 ]; then
      run_one "$P/api-ws-$i" "$model" "$tag" "$cap" "$mode" all all
    else
      run_one "$P/api-ws-$i" "$model" "$tag" "$cap" "$mode" all all &
      pids+=($!)
    fi
    i=$((i + 1))
  done
done
echo "stamp $STAMP, ${#pids[@]} parallel runs started"
if [ ${#pids[@]} -gt 0 ]; then wait "${pids[@]}"; fi
echo "all done $(date +%H:%M:%S)"
