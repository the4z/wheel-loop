"""Export a single seed at full resolution, or compare any two methods."""

import argparse
import csv
from pathlib import Path

import numpy as np
from control import MODES, simulate
from study import LEVELS, OUTCOME, write_rows


def detail(seed, level):
    for name in MODES:
        for t, ref, speed, cmd, raw, integral, applied, load in simulate(
            seed, float(level), name
        ):
            yield {
                "method": name,
                "t": t,
                "ref": ref,
                "speed": speed,
                "cmd": cmd,
                "raw": raw,
                "integral_after": integral,
                "applied": applied,
                "load": load,
            }


def contrast(path, level, metric, left, right):
    pairs = {}
    with path.open(encoding="utf8") as stream:
        for r in csv.DictReader(stream):
            if r["condition"] == level and r[metric]:
                pairs.setdefault(int(r["seed"]), {})[r["method"]] = float(r[metric])
    ids = sorted(k for k, v in pairs.items() if left in v and right in v)
    if not ids:
        raise ValueError(
            "no paired observations for this metric, condition and method pair"
        )
    delta = np.array([pairs[k][left] - pairs[k][right] for k in ids])
    rng = np.random.default_rng(2026)
    boot = np.array([rng.choice(delta, len(ids)).mean() for _ in range(2000)])
    lo, hi = np.percentile(boot, [2.5, 97.5])
    print(f"{metric}, {left} minus {right}, n={len(ids)}")
    print(f"mean {delta.mean():.6g}, paired 95% interval [{lo:.6g}, {hi:.6g}]")
    print(
        f"lower / tied / higher: {(delta < 0).sum()} / {(delta == 0).sum()} / {(delta > 0).sum()}"
    )
    print(f"largest absolute gap at seed {ids[int(abs(delta).argmax())]}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("condition", choices=list(map(str, LEVELS)))
    parser.add_argument("--seed", type=int, default=0)
    parser.add_argument("--out", type=Path, default=Path("trace.csv"))
    parser.add_argument("--compare", nargs=2, metavar=("LEFT", "RIGHT"))
    parser.add_argument("--metric", default=OUTCOME)
    parser.add_argument("--data", type=Path, default=Path("trials.csv"))
    args = parser.parse_args()
    if args.compare:
        contrast(args.data, args.condition, args.metric, *args.compare)
    else:
        rows = list(detail(args.seed, args.condition))
        if not rows:
            parser.exit(1, "No reachable route for this map. No file written.\n")
        write_rows(args.out, rows)
        print(f"{len(rows)} rows in {args.out}")
