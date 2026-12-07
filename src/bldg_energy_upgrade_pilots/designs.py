"""Pilot designs beyond a single before/after group.

Phased rollout ("pipeline" comparison): homes are retrofitted in waves. While a
later wave waits, its homes serve as the comparison group for the earlier wave.
It is the usual way to get a comparison group when every enrolled household is
promised the retrofit, and it is the design most programs can actually run.
"""
from __future__ import annotations

from dataclasses import dataclass

from .power import achieved_power, minimum_detectable_effect


@dataclass(frozen=True)
class Window:
    label: str
    n_treat: int
    n_comp: int
    power: float
    mde: float


def phased_rollout(waves: list[int], effect: float, sd: float, *, alpha: float = 0.05,
                   power: float = 0.8, sided: int = 2) -> list[Window]:
    """Power for each comparison window of a phased rollout.

    ``waves`` lists the homes that FINISH in each wave, in order. In window k,
    waves 1..k are treated and waves k+1.. are the comparison. The last wave has
    no comparison left, so there are ``len(waves) - 1`` windows. Each window
    needs a full measurement year (heating and cooling seasons) before the next
    wave is retrofitted, or the comparison is lost.
    """
    if len(waves) < 2:
        raise ValueError("a phased rollout needs at least two waves")
    if any(w < 1 for w in waves):
        raise ValueError("every wave needs at least one home")
    out = []
    for k in range(1, len(waves)):
        n_t, n_c = sum(waves[:k]), sum(waves[k:])
        out.append(Window(
            label=f"waves 1-{k} treated vs waves {k + 1}-{len(waves)} waiting",
            n_treat=n_t, n_comp=n_c,
            power=achieved_power(effect, sd, n_t, design="two-group", ratio=n_c / n_t, alpha=alpha, sided=sided),
            mde=minimum_detectable_effect(sd, n_t, design="two-group", ratio=n_c / n_t, alpha=alpha,
                                          power=power, sided=sided)))
    return out
