"""Scoring the generated contexts against the probes."""

from __future__ import annotations

from typing import Any

from .engine import tokens


def live_answer(probe: dict[str, Any], turn: int) -> dict[str, Any] | None:
    """The current answer at a checkpoint: last entry with from_turn <= turn."""
    live = [a for a in probe.get("answers", []) if a.get("from_turn", 0) <= turn]
    return live[-1] if live else None


def _found(answer: dict[str, Any], context: str) -> bool:
    ctx = context.lower()
    if "expected_all" in answer:
        return all(exp.lower() in ctx for exp in answer["expected_all"])
    expected = answer.get("expected_any", [])
    return any(exp.lower() in ctx for exp in expected)


def score_checkpoint(turn: int, context: str,
                     probes: list[dict[str, Any]]) -> dict[str, Any]:
    asked = 0
    found = 0
    missing: list[str] = []
    for probe in probes:
        answer = live_answer(probe, turn)
        if answer is None:
            continue  # not asked yet at this checkpoint
        asked += 1
        if _found(answer, context):
            found += 1
        else:
            missing.append(probe["id"])
    return {
        "turn": turn,
        "context_tokens": tokens(context),
        "probes_asked": asked,
        "probes_found": found,
        "missing": missing,
    }
