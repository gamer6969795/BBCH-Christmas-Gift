"""Machine semantics shared by every machine in this repository.

A *machine* is a Python generator. Every value it yields is one step:

* ``yield STEP``        an ordinary step;
* ``yield BEEP``        a beep at cell 0 (Aaronson's beeping machines, Pi_2 level);
* ``yield Beep(c)``     a beep with the head at cell ``c`` (cell-indexed beeping,
                        the BBBB / Pi_3 level, see ``bbbb``);
* ``return value``      the machine HALTS.

Acceptance conditions (each is a property of the infinite run):

========  ==========================================  ==================
Level     The encoded statement is TRUE iff ...        Statement class
========  ==========================================  ==================
halting   the machine never halts                      Pi_1
BBB       it beeps infinitely often                    Pi_2
BBBB      every cell is beeped at only finitely often  Pi_3
========  ==========================================  ==================

A primitive that has no implementation in this environment raises
``PrimitiveUnavailable``; ``run`` reports that as ``blocked`` instead of
pretending the machine halted or beeped.
"""
from __future__ import annotations

from collections import Counter
from dataclasses import dataclass, field
from itertools import count
from typing import Callable, Generator, Iterable, Optional


class PrimitiveUnavailable(RuntimeError):
    """A mathematical primitive the machine needs has no implementation here."""


STEP = None


@dataclass(frozen=True)
class Beep:
    cell: int = 0


BEEP = Beep(0)

Machine = Generator[Optional[Beep], None, object]


@dataclass
class RunReport:
    steps: int = 0
    halted: bool = False
    halt_value: object = None
    blocked: Optional[str] = None
    beeps: int = 0
    last_beep: Optional[int] = None
    cell_beeps: Counter = field(default_factory=Counter)

    def summary(self) -> str:
        if self.halted:
            state = f"HALTED at step {self.steps}: {self.halt_value!r}"
        elif self.blocked:
            state = f"BLOCKED at step {self.steps}: {self.blocked}"
        else:
            state = f"still running after {self.steps} steps"
        beeps = f"{self.beeps} beeps (last at step {self.last_beep})"
        cells = dict(sorted(self.cell_beeps.items())[:12])
        return f"{state}; {beeps}; beeps per cell (first 12): {cells}"


def run(machine: Machine, max_steps: int) -> RunReport:
    """Run ``machine`` for at most ``max_steps`` steps."""
    rep = RunReport()
    while rep.steps < max_steps:
        try:
            ev = next(machine)
        except StopIteration as stop:
            rep.halted, rep.halt_value = True, stop.value
            return rep
        except PrimitiveUnavailable as exc:
            rep.blocked = str(exc)
            return rep
        rep.steps += 1
        if isinstance(ev, Beep):
            rep.beeps += 1
            rep.last_beep = rep.steps
            rep.cell_beeps[ev.cell] += 1
    return rep


# ---------------------------------------------------------------- templates

def pi1(instances: Iterable, holds: Callable[[object], bool]) -> Machine:
    """forall x. holds(x), with ``holds`` decidable. Halts on a counterexample."""
    for x in instances:
        yield STEP
        if not holds(x):
            return ("counterexample", x)


def pi2(instances: Iterable, witness: Callable[[object, int], bool]) -> Machine:
    """forall x exists s. witness(x, s), with ``witness`` decidable.

    Searches s = 0, 1, 2, ... for each x in turn and beeps when a witness is
    found. Beeps forever iff the statement is true; if some x has no witness the
    search never ends and the machine quasihalts.
    """
    for x in instances:
        for s in count():
            yield STEP
            if witness(x, s):
                break
        yield BEEP


def bbbb(inner: Callable[[int], Machine], chunk: int = 1) -> Machine:
    """Combine beeping machines M_0, M_1, ... into one cell-indexed beeping machine.

    ``inner(x)`` is a BBB-level machine that quasihalts iff Sigma_2(x).
    The result 2-quasihalts (every cell beeped at finitely often) iff
    forall x. Sigma_2(x), a Pi_3 statement.

    Stage s starts M_s and runs each live M_x for ``chunk`` steps. If any of them
    beeped, beep at cell f(s) = least such x. If every M_x beeps finitely often,
    f(s) -> infinity, so each cell gets finitely many beeps; if some M_x beeps
    forever, cells 0..x get infinitely many.
    """
    machines: list[Optional[Machine]] = []
    for s in count():
        machines.append(inner(s))
        least = None
        for x, m in enumerate(machines):
            if m is None:
                continue
            for _ in range(chunk):
                try:
                    ev = next(m)
                except StopIteration:   # a halted inner machine beeps no more
                    machines[x] = None
                    break
                yield STEP
                if isinstance(ev, Beep) and least is None:
                    least = x           # machines are scanned in increasing x
        if least is not None:
            yield Beep(least)


# -------------------------------------------------------------- enumeration

def unpair(n: int) -> tuple[int, int]:
    """Inverse Cantor pairing: N -> N x N, a bijection."""
    w = int(((8 * n + 1) ** 0.5 - 1) // 2)
    while w * (w + 1) // 2 > n:
        w -= 1
    while (w + 1) * (w + 2) // 2 <= n:
        w += 1
    y = n - w * (w + 1) // 2
    return w - y, y


def untuple(n: int, k: int) -> tuple[int, ...]:
    """Bijection N -> N^k built from ``unpair``."""
    if k == 1:
        return (n,)
    a, b = unpair(n)
    return (a,) + untuple(b, k - 1)


def tuples(k: int):
    """Every k-tuple of naturals, each exactly once."""
    for n in count():
        yield untuple(n, k)


def zigzag(n: int) -> int:
    """Bijection N -> Z: 0, -1, 1, -2, 2, ..."""
    return n // 2 if n % 2 == 0 else -(n + 1) // 2


# ------------------------------------------------- all-inputs halting (Pi^1_1)

class Oracle:
    """An infinite input tape g: N -> N, read one cell at a time."""

    def __init__(self, g):
        self._g = g

    def __call__(self, i: int) -> int:
        return self._g(i)


def run_on_input(machine_factory, oracle: Oracle, max_steps: int) -> RunReport:
    """Run an all-inputs machine on one infinite input.

    Level "all-inputs halting": the encoded statement is TRUE iff the machine
    halts on EVERY infinite input (equivalently, its computation tree is well
    founded). Such statements are Pi^1_1, beyond every finite beeping level.
    One run can only refute it, by finding an input on which the machine does
    not halt; no finite set of runs can confirm it.
    """
    return run(machine_factory(oracle), max_steps)
