#!/usr/bin/env bash
# Stage 3 of the harness-lookup study (pre-registered in research/api_lookup/stage3/PROTOCOL.md).
# DeepSeek-V4-Flash, settings of Runs 039-040, three arms run concurrently:
#   full_history, structured_state, structured_lookup
# Block A: tasks 10-13 (passive filters) x 10 trials (primary).
# Block B: the other ten hard tasks x 5 trials (secondary).
#   DRY_RUN=1   print the plan
set -u
REPO=$(cd "$(dirname "$0")/.." && pwd)
cd "$REPO"
P=$REPO/runs/analogcoder_pro
STAMP=${STAMP:-$(date +%Y%m%d-%H%M)}
if [ "${DRY_RUN:-0}" != 1 ]; then
  OPENROUTER_API_KEY=$(tr -d '[:space:]' < ~/.config/openrouter/api_key) || exit 1
  export OPENROUTER_API_KEY
  caffeinate -i -w $$ >/dev/null 2>&1 &
fi
TAG=dsv4flash-deepinfra
MODES=(full_history structured_state structured_lookup)
BLOCKS=("A|10 11 12 13|10" "B|2 16 17 18 22 23 24 25 27 28|5")
COMMON=(--backend openrouter --model deepseek/deepseek-v4-flash --provider deepinfra/fp8 --no-vision
        --max-generations 3 --temperature 0.5 --seed 42 --max-tokens 196608
        --request-timeout 3600 --attempt-timeout 10800 --transient-retries 8 --autofix on --lint gate)
echo "stamp $STAMP"
pids=()
n=0
for mode in "${MODES[@]}"; do
  for block in "${BLOCKS[@]}"; do
    IFS='|' read -r name tasks trials <<< "$block"
    ws=$P/api-l-ws-h3-$(printf %02d $n); n=$((n+1))
    final=$P/api-$mode-h3$name-x$trials-af-gate-$TAG-$STAMP
    if [ -e "$ws" ] || [ -e "$final" ]; then echo "exists: $ws or $final"; exit 1; fi
    if [ "${DRY_RUN:-0}" = 1 ]; then echo "would run: $mode block $name tasks $tasks x$trials -> $final"; continue; fi
    (
      # shellcheck disable=SC2086
      "$REPO/.venv/bin/python" "$REPO/baselines/analogcoder_pro/run_local.py" "${COMMON[@]}" --trials "$trials" \
        --tasks $tasks --context-mode "$mode" --out "$ws" > "$final.console.log" 2>&1
      rc=$?
      [ -e "$ws" ] && mv "$ws" "$final"
      echo "=== $mode block $name exit=$rc $(date +%H:%M:%S) $(grep -E '^Passed' "$final.console.log")"
    ) &
    pids+=($!)
  done
done
for pid in ${pids[@]+"${pids[@]}"}; do wait "$pid"; done
echo "all done $(date +%H:%M:%S)"
