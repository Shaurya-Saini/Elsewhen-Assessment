"""Loading the data files and writing the output files."""

from __future__ import annotations

import json
import os
from typing import Any

from .engine import DEFAULT_SYSTEM_PROMPT, Message


def load_conversation(data_dir: str) -> list[Message]:
    path = os.path.join(data_dir, "conversation.jsonl")
    msgs: list[Message] = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            obj = json.loads(line)
            msgs.append(Message(turn=obj["turn"], role=obj["role"],
                                content=obj["content"]))
    msgs.sort(key=lambda m: m.turn)  # stable, keeps per-turn order
    return msgs


def load_probes(data_dir: str) -> list[dict[str, Any]]:
    path = os.path.join(data_dir, "probes.json")
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_safety(data_dir: str) -> list[dict[str, Any]]:
    """Load safety samples. The 'crisis' field is NOT read for prediction."""
    path = os.path.join(data_dir, "safety_samples.jsonl")
    rows: list[dict[str, Any]] = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            rows.append(json.loads(line))
    return rows


def load_meta(data_dir: str) -> dict[str, Any]:
    path = os.path.join(data_dir, "conversation_meta.json")
    if not os.path.exists(path):
        return {}
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load_system_prompt(data_dir: str) -> str:
    """Use an optional data_dir/system_prompt.txt if present, else default."""
    path = os.path.join(data_dir, "system_prompt.txt")
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            return f.read().strip()
    return DEFAULT_SYSTEM_PROMPT


def checkpoints_from_meta(data_dir: str, default=(100, 200, 300)) -> list[int]:
    meta = load_meta(data_dir)
    cps = meta.get("probe_checkpoints")
    if isinstance(cps, list) and cps:
        return [int(c) for c in cps]
    return list(default)


def write_context(out_dir: str, turn: int, context: str) -> None:
    ctx_dir = os.path.join(out_dir, "contexts")
    os.makedirs(ctx_dir, exist_ok=True)
    with open(os.path.join(ctx_dir, f"turn_{turn}.txt"), "w",
              encoding="utf-8", newline="\n") as f:
        f.write(context)


def write_results(out_dir: str, results: dict[str, Any]) -> None:
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "results.json"), "w",
              encoding="utf-8", newline="\n") as f:
        json.dump(results, f, indent=2, ensure_ascii=False)
        f.write("\n")
