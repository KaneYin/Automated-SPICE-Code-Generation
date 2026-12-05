#!/usr/bin/env bash
# Stage 4 addendum (research/api_lookup/stage4/PROTOCOL.md, "Addendum: block B"):
# qwen3.5-9B on the Mixer and Subtractor tasks (19, 27) x 10 trials, three arms concurrently.
# Same settings as sweep_lookup_h4.sh. DRY_RUN=1 prints the plan.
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
TAG=qwen35-9b-deepinfra
BASE=(--backend openrouter --no-vision --max-generations 3 --temperature 0.5 --seed 42 --max-tokens 16384
      --request-timeout 3600 --attempt-timeout 10800 --transient-retries 8 --autofix on --lint gate
      --trials 10 --tasks 19 27
      --model qwen/qwen3.5-9b --provider deepinfra/bf16 --top-p 0.95 --top-k 20 --presence-penalty 1.5)
echo "stamp $STAMP"
pids=()
for mode in full_history structured_state structured_lookup; do
  ws=$P/api-l4b-ws-$TAG-$mode
  final=$P/api-$mode-h4B-x10-af-gate-$TAG-$STAMP
  if [ -e "$ws" ] || [ -e "$final" ]; then echo "exists: $ws or $final"; exit 1; fi
  if [ "${DRY_RUN:-0}" = 1 ]; then echo "would run: $mode -> $final"; continue; fi
  (
    "$REPO/.venv/bin/python" "$REPO/baselines/analogcoder_pro/run_local.py" "${BASE[@]}" \
      --context-mode "$mode" --out "$ws" > "$final.console.log" 2>&1
    rc=$?
    [ -e "$ws" ] && mv "$ws" "$final"
    echo "=== $mode exit=$rc $(date +%H:%M:%S) $(grep -E '^Passed' "$final.console.log")"
  ) &
  pids+=($!)
  sleep 1
done
for pid in ${pids[@]+"${pids[@]}"}; do wait "$pid"; done
echo "all done $(date +%H:%M:%S)"
