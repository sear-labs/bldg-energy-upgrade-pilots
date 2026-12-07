"""Sample size and statistical power for retrofit pilots.

The outcome is the per-home change in energy use, in percent of the home's
weather-normalized baseline (positive = savings). Two designs are covered:

* one group, before and after: every home is retrofitted; test whether the mean
  per-home saving differs from zero (a one-sample t-test on the savings);
* treatment vs comparison: some homes are retrofitted, others are not; test
  whether the treated homes' mean change differs from the comparison homes'
  (a two-sample t-test on the changes, i.e. a difference-in-differences on
  per-home percent change).

Power uses the noncentral t distribution, so it is exact for normally
distributed per-home savings and does not lean on a large-sample normal
approximation. That matters here: pilots are small (Green Warriors had six
occupied homes), and the normal approximation overstates power at small n.

All functions take the standard deviation of per-home savings, ``sd``, in the
same percent units as the effect. It is the number a pilot most needs and most
often lacks; see ``priors.py`` for the values this package ships.
"""
from __future__ import annotations

from dataclasses import dataclass
from math import ceil, sqrt

from scipy import optimize, stats

DESIGNS = ("one-group", "two-group")


def _check(effect: float | None, sd: float, alpha: float, power: float | None) -> None:
    if sd <= 0:
        raise ValueError(f"sd must be positive, got {sd}")
    if not 0 < alpha < 1:
        raise ValueError(f"alpha must be in (0, 1), got {alpha}")
    if power is not None and not 0 < power < 1:
        raise ValueError(f"power must be in (0, 1), got {power}")
    if effect is not None and effect == 0:
        raise ValueError("effect must be non-zero")


def _df_ncp(design: str, effect: float, sd: float, n_treat: float, n_comp: float) -> tuple[float, float]:
    """Degrees of freedom and noncentrality parameter for a design."""
    if design == "one-group":
        return n_treat - 1, effect / sd * sqrt(n_treat)
    if design == "two-group":
        return n_treat + n_comp - 2, effect / (sd * sqrt(1 / n_treat + 1 / n_comp))
    raise ValueError(f"design must be one of {DESIGNS}, got {design!r}")


def achieved_power(effect: float, sd: float, n_treat: float, *, design: str = "one-group",
                   ratio: float = 1.0, alpha: float = 0.05, sided: int = 2) -> float:
    """Probability that a pilot of this size detects a true saving of ``effect`` percent.

    ``n_treat`` is the number of retrofitted homes that finish the study.
    ``ratio`` is comparison homes per treated home (two-group design only).
    ``sided`` is 2 for a two-sided test (the default, and the conservative
    choice) or 1 when only savings, not increases, would count as a result.
    """
    _check(effect, sd, alpha, None)
    if sided not in (1, 2):
        raise ValueError("sided must be 1 or 2")
    n_comp = ratio * n_treat
    df, ncp = _df_ncp(design, abs(effect), sd, n_treat, n_comp)
    if df < 1:
        return float("nan")
    crit = stats.t.ppf(1 - alpha / sided, df)
    p = stats.nct.sf(crit, df, ncp)
    if sided == 2:  # the far tail: significant, but with the wrong sign
        p += stats.nct.cdf(-crit, df, ncp)
    return float(p)


def sample_size(effect: float, sd: float, *, design: str = "one-group", ratio: float = 1.0,
                alpha: float = 0.05, power: float = 0.8, sided: int = 2,
                attrition: float = 0.0) -> SampleSize:
    """Smallest number of homes that detects ``effect`` with the requested power.

    ``attrition`` is the expected share of enrolled homes that will not finish
    (vacancy, a change of occupant, a missing meter). Enrollment is inflated to
    cover it. Green Warriors lost one home in seven to a vacancy, about 14%.
    """
    _check(effect, sd, alpha, power)
    if not 0 <= attrition < 1:
        raise ValueError(f"attrition must be in [0, 1), got {attrition}")
    n = 2
    while achieved_power(effect, sd, n, design=design, ratio=ratio, alpha=alpha, sided=sided) < power:
        n += 1
        if n > 1_000_000:
            raise RuntimeError("no sample size under 1,000,000 reaches the requested power")
    n_comp = ceil(ratio * n) if design == "two-group" else 0
    return SampleSize(design=design, effect=effect, sd=sd, alpha=alpha, power=power, sided=sided,
                      attrition=attrition, n_treat=n, n_comp=n_comp,
                      enroll_treat=ceil(n / (1 - attrition)),
                      enroll_comp=ceil(n_comp / (1 - attrition)) if n_comp else 0,
                      achieved=achieved_power(effect, sd, n, design=design, ratio=ratio,
                                              alpha=alpha, sided=sided))


def minimum_detectable_effect(sd: float, n_treat: int, *, design: str = "one-group",
                              ratio: float = 1.0, alpha: float = 0.05, power: float = 0.8,
                              sided: int = 2) -> float:
    """Smallest true saving (percent) a pilot of ``n_treat`` finishing homes detects with ``power``."""
    _check(None, sd, alpha, power)
    f = lambda e: achieved_power(e, sd, n_treat, design=design, ratio=ratio, alpha=alpha, sided=sided) - power
    hi = sd
    while f(hi) < 0:
        hi *= 2
        if hi > 1e6 * sd:
            raise RuntimeError("power is not reachable at this sample size")
    return float(optimize.brentq(f, 1e-9 * sd, hi, xtol=1e-10))


@dataclass(frozen=True)
class SampleSize:
    """The answer to "how many homes?", with what it assumed."""

    design: str
    effect: float
    sd: float
    alpha: float
    power: float
    sided: int
    attrition: float
    n_treat: int        # treated homes that must FINISH
    n_comp: int         # comparison homes that must finish (0 for one-group)
    enroll_treat: int   # treated homes to ENROLL, after attrition
    enroll_comp: int
    achieved: float     # power actually reached at n_treat (>= power)

    @property
    def enroll_total(self) -> int:
        return self.enroll_treat + self.enroll_comp
