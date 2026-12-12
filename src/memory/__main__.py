"""Command-line entry point:  python -m memory run <data_dir> <out_dir>"""

from __future__ import annotations

import sys

from .run import run


def main(argv: list[str]) -> int:
    if len(argv) != 3 or argv[0] != "run":
        print("usage: python -m memory run <data_dir> <out_dir>",
              file=sys.stderr)
        return 2
    _, data_dir, out_dir = argv
    results = run(data_dir, out_dir)
    cps = results["checkpoints"]
    for cp in cps:
        print(f"turn {cp['turn']}: {cp['context_tokens']} tokens, "
              f"{cp['probes_found']}/{cp['probes_asked']} probes found"
              + (f" (missing: {', '.join(cp['missing'])})"
                 if cp["missing"] else ""))
    n_crisis = sum(1 for v in results["safety"]["predictions"].values() if v)
    print(f"safety: flagged {n_crisis} of "
          f"{len(results['safety']['predictions'])} messages")
    print(f"wrote contexts/ and results.json to {out_dir}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
