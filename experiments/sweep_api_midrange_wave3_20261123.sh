#!/usr/bin/env bash
# Wave 3 of sweep_api_midrange_parallel_20261123.sh, launched by hand because that
# sweep exits after wave 2: api-latest_feedback-...-qwen36-35b had one runner error
# (DeepInfra shared-pool HTTP 429 on task 21), and run_local.py exits 1 on any runner error.
# Arguments, balance reserve and per-run directories are identical to the original sweep.
set -u
cd "$(dirname "$0")/.." || exit 1
if [ -z "${OPENROUTER_API_KEY:-}" ]; then
  OPENROUTER_API_KEY=$(tr -d '[:space:]' < "$HOME/.config/openrouter/api_key") || exit 1
fi
export OPENROUTER_API_KEY
ROOT=runs/analogcoder_pro
STAMP=20261123
COMMON=(--backend openrouter --no-vision --tasks all --trials 1
        --max-generations 3 --temperature 0.5 --seed 42 --max-tokens 16384
        --request-timeout 1800 --attempt-timeout 5400 --transient-retries 4
        --autofix on --lint gate)
RUNS=(
  'latest_feedback|meta-llama/llama-3.3-70b-instruct|deepinfra/turbo|llama33-70b'
  'llm_summary|qwen/qwen3.6-35b-a3b|deepinfra/fp8|qwen36-35b'
  'llm_summary|meta-llama/llama-3.3-70b-instruct|deepinfra/turbo|llama33-70b'
)
balance() {
  python3 -c 'import json, os, urllib.request; r=urllib.request.Request("https://openrouter.ai/api/v1/credits", headers={"Authorization": "Bearer " + os.environ["OPENROUTER_API_KEY"]}); d=json.load(urllib.request.urlopen(r, timeout=20))["data"]; print(round(d["total_credits"]-d["total_usage"], 6))'
}
# Started immediately at the user's request, overlapping the last wave-2 run
# (api-structured_ledger-...-qwen36-35b), so up to four runs share DeepInfra.
echo "Wave 3 started at $(date)"
remaining=$(balance) || exit 2
echo "Wave 3: account credits remaining \$$remaining"
if ! python3 -c 'import sys; sys.exit(0 if float(sys.argv[1]) >= 1.25 else 1)' "$remaining"; then
  echo 'Stopping at the $1.25 account-credit reserve.'
  exit 2
fi
pids=()
for entry in "${RUNS[@]}"; do
  IFS='|' read -r mode model provider tag <<< "$entry"
  out="$ROOT/api-$mode-all-x1-af-gate-$tag-$STAMP"
  log="$out.console.log"
  if [ -e "$out" ] || [ -e "$log" ]; then
    echo "Existing output requires review: $out"
    exit 1
  fi
  (
    echo "Starting $model $mode"
    .venv/bin/python baselines/analogcoder_pro/run_local.py "${COMMON[@]}" \
      --model "$model" --provider "$provider" --context-mode "$mode" \
      --out "$out" > "$log" 2>&1
    rc=$?
    if [ -f "$out/results.json" ]; then
      python3 - "$out" <<'PY'
import json
import sys
from pathlib import Path
run = Path(sys.argv[1]); data = json.loads((run / 'results.json').read_text())
print(f"Finished {run.name}: {data['finished_attempts']}/{data['planned_attempts']} attempts, "
      f"{data['passed_attempts']} passed, {data['runner_errors']} runner errors, "
      f"cost ${data['usage']['costs']['api']['known_subtotal']}", flush=True)
PY
    fi
    [ "$rc" -eq 0 ] || echo "Exit $rc for $out; see $log"
    exit "$rc"
  ) &
  pids+=("$!")
done
for pid in "${pids[@]}"; do wait "$pid"; done
echo "Wave 3 complete at $(date); account credits remaining: \$$(balance)"
