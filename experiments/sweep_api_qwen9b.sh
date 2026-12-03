#!/usr/bin/env bash
# qwen/qwen3.5-9b via OpenRouter, pinned to DeepInfra bf16: the same model as the
# local Ollama qwen3.5:9b sweep (mh16k), with the local sampling defaults
# (Modelfile top_p 0.95, top_k 20, presence_penalty 1.5; temperature 0.5), 16k
# output cap, three generations, auto-fix on, lint gate, vision on.
# All 28 tasks x 5 trials x 5 context modes. Each mode is split into four task
# shards (two long-output tasks each) that run in parallel (20 processes); seeds
# depend only on task and trial, so sharding does not change any request.
# DeepInfra generates ~28 tokens/s per stream, so a 16k reply takes ~10 min:
# timeouts are raised so slow replies are not cut off. 20 streams overflow
# DeepInfra's shared pool (HTTP 429), so unserved requests are resent with
# backoff (--transient-retries 8); waits are recorded per call.
#   SMOKE=1    task 6, one trial, full_history only
#   DRY_RUN=1  print the plan
set -u
cd "$(dirname "$0")/.." || exit 1
P=runs/analogcoder_pro
MODEL=qwen/qwen3.5-9b
PROVIDER=deepinfra/bf16
TAG=qwen35-9b-deepinfra
STAMP=${STAMP:-$(date +%Y%m%d-%H%M)}
MODES=(full_history structured_state structured_ledger latest_feedback llm_summary)
SHARDS=("1 5 9 10 15 17 24" "2 6 11 13 16 19 25" "3 7 12 18 20 21 27" "4 8 14 22 23 26 28")
TRIALS=5
if [ "${SMOKE:-0}" = 1 ]; then MODES=(full_history); SHARDS=("6"); TRIALS=1; fi
COMMON=(--backend openrouter --model "$MODEL" --provider "$PROVIDER"
        --trials "$TRIALS" --max-generations 3 --temperature 0.5 --seed 42
        --top-p 0.95 --top-k 20 --presence-penalty 1.5 --max-tokens 16384
        --request-timeout 3600 --attempt-timeout 10800 --transient-retries 8
        --autofix on --lint gate)
if [ "${DRY_RUN:-0}" != 1 ]; then
  OPENROUTER_API_KEY=$(cat ~/.config/openrouter/api_key) || exit 1
  export OPENROUTER_API_KEY
  caffeinate -i -w $$ >/dev/null 2>&1 &
fi
echo "stamp $STAMP"
pids=()
n=0
for mode in "${MODES[@]}"; do
  for s in "${!SHARDS[@]}"; do
    kind=all-x5; [ "${SMOKE:-0}" = 1 ] && kind=smoke
    ws=$P/api-q-ws-$(printf %02d $n); n=$((n+1))
    final=$P/api-$mode-$kind-s$s-af-gate-$TAG-$STAMP
    if [ -e "$ws" ] || [ -e "$final" ]; then echo "exists: $ws or $final"; exit 1; fi
    if [ "${DRY_RUN:-0}" = 1 ]; then echo "would run: $mode shard $s tasks ${SHARDS[$s]} -> $final"; continue; fi
    (
      # shellcheck disable=SC2086
      .venv/bin/python baselines/analogcoder_pro/run_local.py "${COMMON[@]}" \
        --tasks ${SHARDS[$s]} --context-mode "$mode" --out "$ws" > "$final.console.log" 2>&1
      rc=$?
      [ -e "$ws" ] && mv "$ws" "$final"
      echo "=== $mode s$s exit=$rc $(date +%H:%M:%S) $(grep -E '^Passed' "$final.console.log")"
    ) &
    pids+=($!)
    sleep 2
  done
done
if [ ${#pids[@]} -gt 0 ]; then wait "${pids[@]}"; fi
echo "all done $(date +%H:%M:%S)"
