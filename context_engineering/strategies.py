"""Context strategies for repair requests.

Each strategy receives the full upstream conversation and returns the message
list actually sent to the model. The upstream runner keeps its own full
history, so every strategy is recomputed from the same source of truth.
"""
from __future__ import annotations

import re

from .api_lookup import generated_frames, lookup
from .state import (CLASS_INSTRUCTION, INSTRUCTION, LAYER, VERIFIED_BY_RANK, best_attempt, describe_change,
                    parse_attempts, repeated_failure)

MODES = ("full_history", "latest_feedback", "llm_summary", "structured_state", "structured_ledger",
         "structured_plan", "state_raw_feedback", "latest_feedback_flat", "structured_turn",
         "structured_turn_code", "structured_lookup", "structured_locate", "structured_lookup_v2")
VERSION = "context-strategies-v6"

# Harness lookup (context_engineering/api_lookup.py; grep and exact symbol match, no model call):
#   structured_lookup: structured_state plus the lookup card (grepped checker snippet for errors raised
#                      in the appended testbench, introspected PySpice entry for API misuse). A
#                      testbench error is relabelled CHECKER_CONTRACT and gets that instruction.
#   structured_locate: ablation of structured_lookup for testbench errors: the same relabel and one
#                      sentence saying where the failing line is, without the checker snippet. API
#                      cards are not shown, so for API errors it equals structured_state.
#   structured_lookup_v2: structured_lookup whose testbench card also says when the failing checker line
#                      is itself invalid PySpice (so it always fails and must not be copied).

# Mechanism ablations (each changes one thing relative to an existing mode):
#   state_raw_feedback:   structured_state, but the checker's feedback is sent verbatim in place
#                         of the trimmed evidence and the layer-specific instruction
#   latest_feedback_flat: latest_feedback's content (previous answer + verbatim feedback) in one
#                         fresh user message instead of an assistant turn followed by a user turn
#   structured_turn:      the previous answer as the model's own assistant turn, then the state
#                         block (without repeating the code) as the user turn
#   structured_turn_code: the same, with only the previous code as the assistant turn

# structured_plan: the structured state plus the candidate's own design plan and the
# upstream "explain each change" step, both of which structured_state drops.
PLAN_MAX_CHARS = 3000
PLAN_INSTRUCTION = ("Before writing code, check your design plan above against the failure and state in one or two "
                    "sentences what in the plan or its implementation caused it. Then rewrite the complete corrected "
                    "code, with each modification clearly marked and explained in a comment.")

SUMMARY_SYSTEM = "You summarize failed analog circuit design attempts for a repair step."
SUMMARY_PROMPT = """Below are earlier design attempts for one circuit task and the feedback each received.
Write a summary of at most 150 words for the engineer who will fix the design. Include:
- the intended topology,
- every error observed so far,
- every fix that was tried and whether it helped.
Do not write code. Do not propose new fixes.

{history}
"""


def _strip_code(answer):
    """Reasoning text of an answer; the code is carried separately."""
    return re.sub(r"```.*?```", "[code omitted]", answer, flags=re.DOTALL).strip()


def summary_request(attempts, max_chars=12000):
    """Messages asking the model to summarize everything before the latest feedback."""
    parts = []
    for attempt in attempts:
        parts.append(f"### Attempt {attempt.index + 1} reasoning\n{_strip_code(attempt.answer)}")
        if attempt is not attempts[-1]:
            parts.append(f"### Feedback on attempt {attempt.index + 1}\n{attempt.feedback.strip()}")
    history = "\n\n".join(parts)
    if len(history) > max_chars:
        # Degenerate answers can be very long; the tail holds the latest reasoning.
        history = "... (earlier text truncated)\n" + history[-max_chars:]
    return [{"role": "system", "content": SUMMARY_SYSTEM},
            {"role": "user", "content": SUMMARY_PROMPT.format(history=history)}]


def _code_block(code):
    return f"```python\n{code}\n```" if code else "(no code was produced)"


def _plan_text(answer, max_chars=PLAN_MAX_CHARS):
    """The reasoning part of an answer, capped; the head holds the design plan."""
    plan = _strip_code(answer or "")
    if len(plan) > max_chars:
        plan = plan[:max_chars].rstrip() + "\n... (rest of the plan truncated)"
    return plan


def _lookup_lines(failure, lookup_mode, task_type):
    """(card lines, corrected class or None, card metadata) for the structured_lookup/locate modes."""
    card = lookup(failure.feedback, failure.code, prefer=task_type, version=2 if lookup_mode == "card2" else 1)
    if card is None:
        return [], None, None
    if lookup_mode == "locate":
        if card.kind != "CONTRACT":
            return [], None, None
        source = next((s for _, s in reversed(generated_frames(failure.feedback))), "")
        text = (f"LOOKUP (testbench): the failing line `{source}` is not in your code. It belongs to the checker the "
                f"harness appends after your code ({card.source}).")
        return [text], card.error_class, dict(card.to_dict(), shown="locate")
    return [card.text], card.error_class, dict(card.to_dict(), shown=lookup_mode)


def _state_block(attempts, generation_budget, ledger, plan=False, raw_feedback=False, code_in_turn=False,
                 lookup_mode=None, task_type=None):
    latest = attempts[-1]
    candidate = best_attempt(attempts) if ledger else (latest if latest.code else None)
    rolled_back = ledger and candidate is not None and candidate is not latest
    # The failure shown must be the one that belongs to the candidate shown.
    failure = candidate if rolled_back else latest
    lines = ["## Repair state", "",
             f"ATTEMPT: {len(attempts) + 1} of {generation_budget}" if generation_budget else f"ATTEMPT: {len(attempts) + 1}",
             ""]
    if candidate is None:
        lines += ["CANDIDATE: none; " + ("no attempt so far produced code." if ledger
                                         else "the latest reply contained no code.")]
    elif rolled_back:
        lines += [f"CANDIDATE (attempt {candidate.index + 1}, the best so far; later attempts were worse and are discarded):",
                  _code_block(candidate.code)]
    elif code_in_turn:
        lines += [f"CANDIDATE: your previous answer above (attempt {candidate.index + 1})."]
    else:
        lines += [f"CANDIDATE (attempt {candidate.index + 1}):", _code_block(candidate.code)]
    verified = list(VERIFIED_BY_RANK.get(failure.rank, [])) if candidate is not None else []
    for attempt in attempts if ledger else [latest]:
        verified += [fact for fact in attempt.facts if fact not in verified]
    if verified:
        lines += ["", "VERIFIED (keep these working):"] + [f"- {fact}" for fact in verified]
    card_lines, corrected_class, card_meta = ([], None, None)
    if lookup_mode and candidate is not None:
        card_lines, corrected_class, card_meta = _lookup_lines(failure, lookup_mode, task_type)
    error_class = corrected_class or failure.error_class
    layer = LAYER[error_class]
    lines += ["", f"FAILURE: layer={layer} class={error_class}"]
    if raw_feedback:
        lines += ["FEEDBACK (verbatim from the checker):", failure.feedback.strip()]
    else:
        if failure.affected_nodes:
            lines += [f"AFFECTED NODES: {', '.join(failure.affected_nodes)}"]
        if failure.evidence:
            lines += ["EVIDENCE:", failure.evidence]
        if card_lines:
            lines += [""] + card_lines
    if ledger:
        lines += ["", "TRIED (do not repeat a change that did not help):"]
        previous_code = ""
        for attempt in attempts:
            outcome = attempt.error_class + (f": {attempt.headline}" if attempt.headline else "")
            lines.append(f"{attempt.index + 1}. {describe_change(previous_code, attempt.code)} -> {outcome}")
            previous_code = attempt.code or previous_code
    instruction = CLASS_INSTRUCTION.get(error_class, INSTRUCTION[layer])
    if candidate is None:
        instruction = INSTRUCTION["OUTPUT_FORMAT"]
    elif ledger and repeated_failure(attempts):
        instruction = ("The last two attempts failed in the same way, so the previous kind of fix does not work. "
                       "Take a different approach. " + instruction)
    plan_chars = 0
    if plan and candidate is not None:
        plan_text = _plan_text(candidate.answer)
        if plan_text:
            plan_chars = len(plan_text)
            # The plan goes just before the candidate code it produced.
            at = lines.index(f"CANDIDATE (attempt {candidate.index + 1}):")
            lines[at:at] = [f"YOUR DESIGN PLAN (attempt {candidate.index + 1}, code omitted):", plan_text, ""]
            instruction = instruction + " " + PLAN_INSTRUCTION
    if not raw_feedback:  # the verbatim feedback already ends with the checker's own instruction
        lines += ["", "INSTRUCTION: " + instruction]
    state = {"candidate_attempt": candidate.index if candidate is not None else None,
             "rolled_back": bool(rolled_back), "layer": failure.layer, "error_class": failure.error_class,
             "affected_nodes": failure.affected_nodes, "repeated_failure": bool(ledger and repeated_failure(attempts)),
             "attempt_classes": [a.error_class for a in attempts]}
    if lookup_mode:
        state["lookup"] = card_meta
        state["original_error_class"] = failure.error_class
        state["error_class"], state["layer"] = error_class, layer
    if plan:
        state["plan_chars"] = plan_chars
    return "\n".join(lines), state


def _fresh_prompt(prefix, addition):
    """Task prompt first (stable cache prefix), then the per-round addition."""
    messages = [dict(m) for m in prefix]
    messages[-1]["content"] = messages[-1]["content"].rstrip() + "\n\n" + addition
    return messages


def build_context(mode, messages, generation_budget=None, summarize=None, executed_codes=None, task_type=None):
    """Return (messages to send, metadata describing what was done).

    `summarize` is a callable taking summary-request messages and returning
    the summary text; it is required only for `llm_summary`.
    `executed_codes` maps attempt index -> the code actually executed when the
    harness auto-fix rewrote that attempt; it replaces the code extracted from
    the answer, so the candidate shown is the code that was run.
    `task_type` (e.g. "LowPass") lets the lookup modes attribute a failing
    testbench line to the task's own checker.
    """
    if mode not in MODES:
        raise ValueError(f"Unknown context mode {mode!r}; choose from {MODES}")
    metadata = {"version": VERSION, "mode": mode, "applied": False,
                "original_messages": len(messages), "original_chars": sum(len(m["content"]) for m in messages
                                                                           if isinstance(m["content"], str))}
    if mode == "full_history":
        return messages, metadata
    try:
        prefix, attempts = parse_attempts(messages)
    except ValueError as exc:
        # Unrecognized shape: send unchanged rather than guess.
        metadata["skipped_reason"] = str(exc)
        return messages, metadata
    if executed_codes:
        for attempt in attempts:
            if attempt.index in executed_codes:
                attempt.code = executed_codes[attempt.index]
        metadata["executed_code_attempts"] = sorted(i for i in executed_codes if i < len(attempts))
    latest = attempts[-1]
    if mode == "llm_summary":
        summary = summarize(summary_request(attempts)) if summarize is not None else None
        if summary and summary.strip():
            addition = "\n".join([
                "## Summary of previous attempts", summary.strip(), "",
                "## Latest candidate", _code_block(latest.code), "",
                "## Latest feedback", latest.feedback.strip()])
            result = _fresh_prompt(prefix, addition)
            metadata["summary_chars"] = len(summary)
        else:
            metadata["fallback"] = "latest_feedback"
            mode = "latest_feedback"
    if mode == "latest_feedback":
        result = [dict(m) for m in prefix] + [
            {"role": "assistant", "content": latest.answer}, {"role": "user", "content": latest.feedback}]
    elif mode == "latest_feedback_flat":
        result = _fresh_prompt(prefix, "\n".join([
            "## Your previous answer", latest.answer.strip(), "",
            "## Feedback on your previous answer", latest.feedback.strip()]))
    elif mode in {"structured_turn", "structured_turn_code"} and latest.code:
        block, state = _state_block(attempts, generation_budget, ledger=False, code_in_turn=True)
        turn = latest.answer if mode == "structured_turn" else _code_block(latest.code)
        result = [dict(m) for m in prefix] + [{"role": "assistant", "content": turn},
                                               {"role": "user", "content": block}]
        metadata["state"] = state
    elif mode in {"structured_lookup", "structured_locate", "structured_lookup_v2"}:
        lookup_mode = {"structured_lookup": "card", "structured_locate": "locate", "structured_lookup_v2": "card2"}[mode]
        block, state = _state_block(attempts, generation_budget, ledger=False, lookup_mode=lookup_mode,
                                    task_type=task_type)
        result = _fresh_prompt(prefix, block)
        metadata["state"] = state
    elif mode in {"structured_state", "structured_ledger", "structured_plan", "state_raw_feedback",
                  "structured_turn", "structured_turn_code"}:
        # structured_turn*: without code there is nothing to put in the assistant turn; send the state alone
        block, state = _state_block(attempts, generation_budget, ledger=mode == "structured_ledger",
                                    plan=mode == "structured_plan", raw_feedback=mode == "state_raw_feedback")
        result = _fresh_prompt(prefix, block)
        metadata["state"] = state
    metadata.update(applied=True, sent_messages=len(result), sent_chars=sum(len(m["content"]) for m in result))
    return result, metadata
