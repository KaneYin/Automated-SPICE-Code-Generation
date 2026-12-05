# Stage 2c pre-registration (H2c + out-of-sample H2): lookup card v2 on held-out items

Locked 2026-12-05, before any Stage 2c reply was generated. Stage 2 and Stage 3 results are known (that is why this test exists); the items below were never replayed.

## Motivation (from Stage 2, exploratory)

In Stage 2, 35 of 160 `structured_lookup` replies on CONTRACT items copied the filter checker's invalid fallback (`circuit.V('in', 'Vin', circuit.gnd, dc_value=0, ac_value=1)`) into their own code and failed on it. The v1 card shows the line but not that it is itself invalid PySpice.

## Change under test

`structured_lookup_v2` = `structured_lookup` whose CONTRACT card, when the failing checker line is itself an API misuse (the API lookup run on that line returns a card), adds: "The marked checker line is itself not valid PySpice, so it fails every time it runs: <API card, two lines>. Do not copy it. The only way past it is to make the condition above it true, so the checker never runs that line." (`context_engineering/api_lookup.py`, `contract_card(version=2)`). For checker lines that are valid code (Mixer, Subtractor) the card is identical to v1.

## Items

Held out from Stage 2: `replay.py select --exclude stage2_items.jsonl --only-set CONTRACT --seed 1` drops every (run, task, trial) and every code string used in Stage 2, applies the same rule, and draws 40 of the remaining 67 candidates (`../data/stage2c_items_heldout.jsonl`: 25 filter-checker items, 8 Subtractor, 7 Mixer; written by DeepSeek 29, qwen3.5-9B 10, GPT-6 Luna 1).

## Arms, model, sampling

`structured_state`, `structured_lookup` (v1), `structured_lookup_v2`. DeepSeek-V4-Flash, `deepinfra/fp8`, temperature 0.5, reasoning off, max_tokens 32768, 4 samples per item and arm, same seed across arms within (item, sample). 40 × 3 × 4 = 480 requests. Budget stop $0.30.

## Outcomes and decisions (`analyze.py --filters`)

Outcomes and the bootstrap are as in `PROTOCOL.md` (paired item means, 95% item bootstrap, 10,000 resamples, seed 0; task-cluster as sensitivity).

| ID | Contrast | Items | Outcome | Supported if |
|---|---|---|---|---|
| H2c (primary) | v2 − v1 | the 25 filter-checker items (where the card text differs) | passed | CI lower bound > 0 |
| H2c-s | v2 − v1 | all 40 | passed | reported |
| H2-rep | v1 − state | all 40 | cleared | CI lower bound > 0 (out-of-sample replication of H2) |
| copy rate | per arm | filter items | share of replies whose next failure is `Unknown argument ac_value` raised in their own code | reported |

## Predictions

- Copy rate: v1 about 20% of filter-item replies, v2 under 8%.
- H2c: v2 − v1 passed on filter items about +10 pp (could be smaller: some copies may become other failures, not passes).
- H2-rep: v1 − state cleared at least +40 pp.
