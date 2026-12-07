"""Render a pilot evaluation plan (Markdown) from a design and a prior.

The plan is the section a partner pastes into a proposal budget narrative: what
is measured, how many homes, how savings will be computed and reported. Numbers
in it are computed here, never typed, so the text and the arithmetic agree.
"""
from __future__ import annotations

from importlib import resources
from string import Template

from .dataspec import MIN_BASELINE_DAYS, MIN_REPORTING_DAYS, ROSTER_FIELDS
from .power import minimum_detectable_effect, sample_size
from .priors import Prior


def _sizes_table(sd: float, attrition: float, effects=(5, 10, 15, 20)) -> str:
    rows = ["| Saving to detect | Before/after, one group | Treatment vs comparison |",
            "|---|---|---|"]
    for e in effects:
        one = sample_size(e, sd, design="one-group", attrition=attrition)
        two = sample_size(e, sd, design="two-group", attrition=attrition)
        rows.append(f"| {e}% | enroll {one.enroll_treat} ({one.n_treat} finishing) "
                    f"| enroll {two.enroll_treat} + {two.enroll_comp} ({two.n_treat} + {two.n_comp} finishing) |")
    return "\n".join(rows)


def render_plan(*, program: str, measures: str, homes_available: int, prior: Prior,
                target_effect: float = 10.0, design: str = "two-group",
                alpha: float = 0.05, power: float = 0.8) -> str:
    """Return the evaluation-plan Markdown for one pilot."""
    size = sample_size(target_effect, prior.sd_pct, design=design, alpha=alpha, power=power,
                       attrition=prior.attrition)
    n_finish = int(homes_available * (1 - prior.attrition)) if design == "one-group" \
        else int(homes_available / 2 * (1 - prior.attrition))
    mde = minimum_detectable_effect(prior.sd_pct, max(n_finish, 2), design=design, alpha=alpha, power=power)
    fits = homes_available >= size.enroll_total
    roster = "\n".join(f"| `{f.name}` | {'yes' if f.required else 'no'} | {f.meaning} |" for f in ROSTER_FIELDS)
    tpl = Template(resources.files("bldg_energy_upgrade_pilots").joinpath("data/plan_template.md").read_text(encoding="utf-8"))
    return tpl.substitute(
        program=program, measures=measures, design=design.replace("-", " "),
        target=f"{target_effect:g}", alpha=f"{alpha:g}", power=f"{power:.0%}",
        sd=f"{prior.sd_pct:g}", attrition=f"{prior.attrition:.0%}", prior_source=prior.source,
        enroll_treat=size.enroll_treat, enroll_comp=size.enroll_comp, enroll_total=size.enroll_total,
        n_treat=size.n_treat, n_comp=size.n_comp, homes_available=homes_available,
        verdict=("is enough" if fits else f"is not enough; it needs {size.enroll_total}"),
        mde=f"{mde:.1f}", sizes_table=_sizes_table(prior.sd_pct, prior.attrition),
        roster_table=roster, baseline_days=MIN_BASELINE_DAYS, reporting_days=MIN_REPORTING_DAYS)
