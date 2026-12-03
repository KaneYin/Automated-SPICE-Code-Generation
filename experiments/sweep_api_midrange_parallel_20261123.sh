#!/usr/bin/env bash
# Completes the nine midrange runs other than the already-running Qwen full_history.
# Runs three at a time, checks the account balance before each wave, and leaves
# every run in a separate directory with its own request/response and cost data.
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
  'full_history|meta-llama/llama-3.3-70b-instruct|deepinfra/turbo|llama33-70b'
  'structured_state|qwen/qwen3.6-35b-a3b|deepinfra/fp8|qwen36-35b'
  'structured_state|meta-llama/llama-3.3-70b-instruct|deepinfra/turbo|llama33-70b'
  'structured_ledger|qwen/qwen3.6-35b-a3b|deepinfra/fp8|qwen36-35b'
  'structured_ledger|meta-llama/llama-3.3-70b-instruct|deepinfra/turbo|llama33-70b'
  'latest_feedback|qwen/qwen3.6-35b-a3b|deepinfra/fp8|qwen36-35b'
  'latest_feedback|meta-llama/llama-3.3-70b-instruct|deepinfra/turbo|llama33-70b'
  'llm_summary|qwen/qwen3.6-35b-a3b|deepinfra/fp8|qwen36-35b'
  'llm_summary|meta-llama/llama-3.3-70b-instruct|deepinfra/turbo|llama33-70b'
)
balance() {
  python3 -c 'import json, os, urllib.request; r=urllib.request.Request("https://openrouter.ai/api/v1/credits", headers={"Authorization": "Bearer " + os.environ["OPENROUTER_API_KEY"]}); d=json.load(urllib.request.urlopen(r, timeout=20))["data"]; print(round(d["total_credits"]-d["total_usage"], 6))'
}
for ((start=0; start<${#RUNS[@]}; start+=3)); do
  remaining=$(balance) || exit 2
  echo "Wave $((start/3+1)): account credits remaining \$$remaining"
  if ! python3 -c 'import sys; sys.exit(0 if float(sys.argv[1]) >= 1.25 else 1)' "$remaining"; then
    echo 'Stopping at the $1.25 account-credit reserve.'
    exit 2
  fi
  pids=()
  for ((index=start; index<start+3 && index<${#RUNS[@]}; index++)); do
    IFS='|' read -r mode model provider tag <<< "${RUNS[$index]}"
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
      if [ "$rc" -eq 0 ]; then
        python3 - "$out" <<'PY'
import json
import sys
from pathlib import Path
run = Path(sys.argv[1]); data = json.loads((run / 'results.json').read_text())
print(f"Finished {run.name}: {data['finished_attempts']}/{data['planned_attempts']} attempts, "
      f"{data['passed_attempts']} passed, {data['runner_errors']} runner errors, "
      f"cost ${data['usage']['costs']['api']['known_subtotal']}", flush=True)
PY
      else
        echo "Failed $out with exit $rc; see $log"
      fi
      exit "$rc"
    ) &
    pids+=("$!")
  done
  failed=0
  for pid in "${pids[@]}"; do wait "$pid" || failed=1; done
  [ "$failed" -eq 0 ] || exit 1
done
echo "Sweep complete; account credits remaining: \$$(balance)"
