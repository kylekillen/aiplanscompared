#!/usr/bin/env python3
"""Show what moved between two versions of paper/results.json.

    python3 tools/diff_results.py BEFORE.json AFTER.json [--prefix site/] [--tol 0] [--limit 200] [--check]

Flattens both files to key paths (site/outcomes/pick/...) and prints the leaves that were removed, added or changed,
with the largest relative changes first. --prefix keeps only keys under a path. --tol ignores numeric changes whose
relative size is at or below it. --check exits 1 if anything differs (used to confirm a refactor moved no number).
Standard library only.
"""
import argparse, json, sys


def flat(x, p="", out=None):
    out = {} if out is None else out
    if isinstance(x, dict):
        for k, v in x.items(): flat(v, f"{p}/{k}" if p else k, out)
    elif isinstance(x, list):
        for i, v in enumerate(x): flat(v, f"{p}/{i}", out)
    else:
        out[p] = x
    return out


def isnum(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool)


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("before"); ap.add_argument("after")
    ap.add_argument("--prefix", default="")
    ap.add_argument("--tol", type=float, default=0.0)
    ap.add_argument("--limit", type=int, default=200)
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    A = {k: v for k, v in flat(json.load(open(a.before))).items() if k.startswith(a.prefix)}
    B = {k: v for k, v in flat(json.load(open(a.after))).items() if k.startswith(a.prefix)}
    removed = sorted(set(A) - set(B)); added = sorted(set(B) - set(A)); changed = []
    for k in sorted(set(A) & set(B)):
        x, y = A[k], B[k]
        if x == y: continue
        if isnum(x) and isnum(y):
            rel = abs(y - x) / max(abs(x), 1e-12)
            if rel <= a.tol: continue
            changed.append((rel, k, x, y))
        else:
            changed.append((float("inf"), k, x, y))
    changed.sort(key=lambda t: -t[0])
    print(f"{len(A)} leaves before, {len(B)} after | removed {len(removed)}, added {len(added)}, changed {len(changed)}")
    for k in removed[:a.limit]: print(f"  removed  {k} = {A[k]!r:.80}")
    for k in added[:a.limit]: print(f"  added    {k} = {B[k]!r:.80}")
    for rel, k, x, y in changed[:a.limit]:
        tag = f"{rel:+.1%}" if rel != float("inf") else "text"
        print(f"  changed  {k}: {x!r:.60} -> {y!r:.60}  ({tag})")
    if a.check and (removed or added or changed): sys.exit(1)


if __name__ == "__main__":
    main()
