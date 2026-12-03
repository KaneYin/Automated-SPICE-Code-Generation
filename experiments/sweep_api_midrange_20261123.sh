#!/usr/bin/env bash
# AnalogCoder-Pro midrange model comparison, 28 tasks x 1 trial x 5 modes.
# Both models use text-only feedback, the same output cap and harness settings.
# Results are ignored by Git and remain under runs/analogcoder_pro/.
set -euo pipefail
cd "$(dirname "$0")/.." || exit 1

if [ -z "${OPENROUTER_API_KEY:-}" ]; then
  OPENROUTER_API_KEY=$(tr -d '[:space:]' < "$HOME/.config/openrouter/api_key")
fi
export OPENROUTER_API_KEY

balance() {
  python3 -c 'import json, os, urllib.request; r=urllib.request.Request("https://openrouter.ai/api/v1/credits", headers={"Authorization": "Bearer " + os.environ["OPENROUTER_API_KEY"]}); d=json.load(urllib.request.urlopen(r, timeout=20))["data"]; print(round(d["total_credits"]-d["total_usage"], 6))'
}

STAMP=20261123
ROOT=runs/analogcoder_pro
MODES=(full_history structured_state structured_ledger latest_feedback llm_summary)
MODELS=("qwen/qwen3.6-35b-a3b|deepinfra/fp8|qwen36-35b"
        "meta-llama/llama-3.3-70b-instruct|deepinfra/turbo|llama33-70b")
COMMON=(--backend openrouter --no-vision --tasks all --trials 1
        --max-generations 3 --temperature 0.5 --seed 42 --max-tokens 16384
        --request-timeout 1800 --attempt-timeout 5400 --transient-retries 4
        --autofix on --lint gate)

for mode in "${MODES[@]}"; do
  for entry in "${MODELS[@]}"; do
    IFS='|' read -r model provider tag <<< "$entry"
    out="$ROOT/api-$mode-all-x1-af-gate-$tag-$STAMP"
    log="$out.console.log"
    if [ -e "$out" ] || [ -e "$log" ]; then
      echo "Existing output requires review: $out"
      exit 1
    fi
    remaining=$(balance)
    echo "Starting $model $mode; account credits remaining: \$$remaining"
    if ! python3 -c 'import sys; sys.exit(0 if float(sys.argv[1]) >= 1.25 else 1)' "$remaining"; then
      echo "Stopping before the next run because remaining credit is below the \$1.25 reserve."
      exit 2
    fi
    .venv/bin/python baselines/analogcoder_pro/run_local.py "${COMMON[@]}" \
      --model "$model" --provider "$provider" --context-mode "$mode" \
      --out "$out" > "$log" 2>&1
    python3 - "$out" <<'PY'
import json
import sys
from pathlib import Path
run = Path(sys.argv[1])
data = json.loads((run / 'results.json').read_text())
print(f"Finished {run.name}: {data['finished_attempts']}/{data['planned_attempts']} attempts, "
      f"{data['passed_attempts']} passed, {data['runner_errors']} runner errors, "
      f"cost ${data['usage']['costs']['api']['known_subtotal']}", flush=True)
PY
  done
done
echo "Sweep complete; account credits remaining: \$$(balance)"
