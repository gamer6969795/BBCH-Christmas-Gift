#!/usr/bin/env python3
"""Run one of the machines for a bounded number of steps.

    python run.py poincare --steps 20000
    python run.py bsd --steps 5000 --skip-unavailable
    python run.py hodge
    python run.py hodge-full
    python run.py navier-stokes
"""
import argparse
from collections import Counter

from millennium import bsd, hodge, hodge_full, navier_stokes, poincare
from millennium.runtime import Oracle, run

LEVEL = {"poincare": "halting (Pi_1)", "bsd": "BBB (Pi_2)",
         "hodge": "BBB (Pi_2)", "hodge-full": "all-inputs halting (Pi^1_1)",
         "navier-stokes": "BBBB (Pi_3)"}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("problem", choices=sorted(LEVEL))
    ap.add_argument("--steps", type=int, default=5000)
    ap.add_argument("--skip-unavailable", action="store_true",
                    help="BSD/Hodge only: skip (without beeping) instances that need a "
                         "missing primitive. Partial exploration, not the encoding.")
    a = ap.parse_args()
    skipped = []
    if a.problem == "poincare":
        m = poincare.machine()
    elif a.problem == "bsd":
        m = bsd.machine(a.skip_unavailable, skipped)
    elif a.problem == "hodge":
        m = hodge.machine(a.skip_unavailable, skipped)
    elif a.problem == "hodge-full":
        # One sample input tape (all zeros). The statement is about EVERY tape.
        m = hodge_full.machine(Oracle(lambda i: 0))
    else:
        m = navier_stokes.machine()
    print(f"{a.problem}: {LEVEL[a.problem]}")
    print(run(m, a.steps).summary())
    if skipped:
        reasons = Counter(r for _, r in skipped)
        print(f"skipped {len(skipped)} instances:")
        for r, c in reasons.most_common(5):
            print(f"  {c:6d}  {r}")


if __name__ == "__main__":
    main()
