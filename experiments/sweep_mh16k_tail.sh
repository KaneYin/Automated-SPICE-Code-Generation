#!/usr/bin/env bash
# Completes the 16k full_history baseline: tasks that did not hit the 4k cap
# (11, 12, 14, 24, 25) are rerun at 16k, because control task 15 showed that
# a larger context window can change the sample even with the same seed.
# Waits for the main sweep to finish, then uses the same workspace path.
set -u
cd "$(dirname "$0")/.." || exit 1
P=runs/analogcoder_pro
WS=$P/hf-modes-workspace
STAMP=20261118-0223
while pgrep -f "sweep_mh16k.sh" >/dev/null; do sleep 60; done
final=$P/mh16k-full_history-remaining-af-gate-qwen35-9b-$STAMP
if [ -e "$WS" ]; then echo "workspace exists, stopping"; exit 1; fi
echo "=== full_history (remaining) start $(date +%H:%M:%S)"
caffeinate -i .venv/bin/python baselines/analogcoder_pro/run_local.py --model qwen3.5:9b --trials 1 \
  --max-generations 3 --temperature 0.5 --seed 42 --context 65536 --max-tokens 16384 \
  --request-timeout 1800 --attempt-timeout 5400 --autofix on --lint gate \
  --tasks 11 12 14 24 25 --context-mode full_history --out "$WS" > "$final.console.log" 2>&1
rc=$?
if [ -e "$WS" ]; then mv "$WS" "$final"; fi
echo "=== full_history (remaining) exit=$rc $(date +%H:%M:%S) -> $final"
grep -E "^Passed|WARNING" "$final.console.log"
