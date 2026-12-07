"""Command line: ``python -m bldg_energy_upgrade_pilots <command> ...``.

    size     how many homes to detect a given saving
    mde      the smallest saving a given number of homes can detect
    phased   power in each window of a phased rollout
    plan     write an evaluation plan (Markdown)
    check    validate a roster or readings CSV against the data spec
"""
from __future__ import annotations

import argparse
import sys

from .dataspec import validate_readings, validate_roster
from .designs import phased_rollout
from .plan import render_plan
from .power import DESIGNS, minimum_detectable_effect, sample_size
from .priors import get_prior, load_priors


def _sd(args) -> float:
    return args.sd if args.sd is not None else get_prior(args.prior).sd_pct


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser(prog="bldg_energy_upgrade_pilots", description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)

    def common(sp):
        sp.add_argument("--sd", type=float, help="sd of per-home savings, percentage points")
        sp.add_argument("--prior", default="green_warriors_2024", choices=sorted(load_priors()),
                        help="use this prior's sd when --sd is not given")
        sp.add_argument("--alpha", type=float, default=0.05)
        sp.add_argument("--power", type=float, default=0.8)
        sp.add_argument("--sided", type=int, default=2, choices=(1, 2))

    s = sub.add_parser("size"); common(s)
    s.add_argument("--effect", type=float, required=True, help="saving to detect, percent")
    s.add_argument("--design", choices=DESIGNS, default="one-group")
    s.add_argument("--ratio", type=float, default=1.0, help="comparison homes per treated home")
    s.add_argument("--attrition", type=float, default=0.0)

    m = sub.add_parser("mde"); common(m)
    m.add_argument("--homes", type=int, required=True, help="treated homes that finish")
    m.add_argument("--design", choices=DESIGNS, default="one-group")
    m.add_argument("--ratio", type=float, default=1.0)

    ph = sub.add_parser("phased"); common(ph)
    ph.add_argument("--waves", type=int, nargs="+", required=True, help="homes finishing in each wave")
    ph.add_argument("--effect", type=float, required=True)

    pl = sub.add_parser("plan")
    pl.add_argument("--program", required=True)
    pl.add_argument("--measures", required=True)
    pl.add_argument("--homes", type=int, required=True, help="homes the program can enroll")
    pl.add_argument("--effect", type=float, default=10.0)
    pl.add_argument("--design", choices=DESIGNS, default="two-group")
    pl.add_argument("--prior", default="green_warriors_2024", choices=sorted(load_priors()))
    pl.add_argument("--out", help="write here instead of stdout")

    c = sub.add_parser("check")
    c.add_argument("kind", choices=("roster", "readings"))
    c.add_argument("path")

    a = p.parse_args(argv)
    if a.cmd == "size":
        r = sample_size(a.effect, _sd(a), design=a.design, ratio=a.ratio, alpha=a.alpha, power=a.power,
                        sided=a.sided, attrition=a.attrition)
        print(f"{a.design}: {r.n_treat} treated" + (f" + {r.n_comp} comparison" if r.n_comp else "")
              + f" must finish (power {r.achieved:.2f}); enroll {r.enroll_total} at {a.attrition:.0%} attrition")
    elif a.cmd == "mde":
        e = minimum_detectable_effect(_sd(a), a.homes, design=a.design, ratio=a.ratio, alpha=a.alpha,
                                      power=a.power, sided=a.sided)
        print(f"{a.design}, {a.homes} treated homes: detects a saving of {e:.1f}% with {a.power:.0%} power")
    elif a.cmd == "phased":
        for w in phased_rollout(a.waves, a.effect, _sd(a), alpha=a.alpha, power=a.power, sided=a.sided):
            print(f"{w.label}: {w.n_treat} vs {w.n_comp}, power {w.power:.2f}, detects {w.mde:.1f}%")
    elif a.cmd == "plan":
        text = render_plan(program=a.program, measures=a.measures, homes_available=a.homes,
                           prior=get_prior(a.prior), target_effect=a.effect, design=a.design)
        if a.out:
            with open(a.out, "w", encoding="utf-8") as fh:
                fh.write(text)
            print(f"wrote {a.out}")
        else:
            sys.stdout.write(text)
    elif a.cmd == "check":
        probs = (validate_roster if a.kind == "roster" else validate_readings)(a.path)
        for pr in probs:
            print(f"row {pr.row} {pr.column}: {pr.message}")
        print("OK" if not probs else f"{len(probs)} problem(s)")
        return 1 if probs else 0
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
