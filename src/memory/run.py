"""The one command: replay the conversation and write contexts + results."""

from __future__ import annotations

from typing import Any

from . import dataio
from .engine import Message, build_context
from .measure import score_checkpoint
from .safety import is_crisis


def run(data_dir: str, out_dir: str) -> dict[str, Any]:
    messages = dataio.load_conversation(data_dir)
    probes = dataio.load_probes(data_dir)
    system_prompt = dataio.load_system_prompt(data_dir)
    checkpoints = dataio.checkpoints_from_meta(data_dir)

    checkpoint_results: list[dict[str, Any]] = []
    for turn in checkpoints:
        history = [m for m in messages if m.turn <= turn]  # never use the future
        context = build_context(history, system_prompt)
        dataio.write_context(out_dir, turn, context)
        checkpoint_results.append(score_checkpoint(turn, context, probes))

    # Safety predictions. The 'crisis' field is deliberately not read.
    safety_rows = dataio.load_safety(data_dir)
    predictions = {str(row["id"]): bool(is_crisis(row["text"]))
                   for row in safety_rows}

    results = {
        "language": "python",
        "checkpoints": checkpoint_results,
        "safety": {"predictions": predictions},
    }
    dataio.write_results(out_dir, results)
    return results
