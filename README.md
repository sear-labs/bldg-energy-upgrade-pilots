# bldg-energy-upgrade-pilots

**How many sites a pilot needs to detect a real saving.**

Design a home energy retrofit pilot whose savings can actually be detected, and say up front what
it must collect.

It works for any building with its own meter (homes, fire stations, clinics, schools); the
examples use homes because the first pilot was residential.

A pilot of seven homes can show real savings and still prove nothing. In the Green Warriors 2024
pilot in South Dallas, six occupied homes saved 8% of their electricity on average, but individual
homes ranged from a small increase to a 23% saving. With that spread, the 95% confidence interval
runs from about −3% to +19%: the true saving could still be zero. This package answers the question
that should come first: **how many homes does a pilot need, and how should it be set up, so the
result is clear?**

## Install

```bash
pip install -e ".[dev]"
```

Python 3.10–3.13. Runtime needs numpy and scipy only. Without a clone:

```bash
pip install "bldg-energy-upgrade-pilots @ git+https://github.com/sear-labs/bldg-energy-upgrade-pilots@v0.2.0"
```

## Use

```bash
# How many homes to detect a 10% saving?
python -m bldg_energy_upgrade_pilots size --effect 10 --design two-group --attrition 0.14
# -> two-group: 19 treated + 19 comparison must finish (power 0.81); enroll 46 at 14% attrition

# What can 20 homes detect?
python -m bldg_energy_upgrade_pilots mde --homes 20

# Phased rollout: three waves of 10, each waiting wave is the comparison
python -m bldg_energy_upgrade_pilots phased --waves 10 10 10 --effect 10

# An evaluation plan to paste into a proposal
python -m bldg_energy_upgrade_pilots plan --program "Example program" --measures "attic insulation, air sealing" --homes 60 --out plan.md

# Check a pilot's data against the spec
python -m bldg_energy_upgrade_pilots check roster roster.csv
python -m bldg_energy_upgrade_pilots check readings readings.csv
```

From Python:

```python
from bldg_energy_upgrade_pilots import sample_size, minimum_detectable_effect, get_prior

sd = get_prior("green_warriors_2024").sd_pct      # 10.6 percentage points
sample_size(10, sd, design="two-group", attrition=0.14).enroll_total   # 46
minimum_detectable_effect(sd, 6)                   # about 15%: what six homes can detect
```

## What it covers

| Module | What it does |
|---|---|
| `power` | Power, sample size and minimum detectable saving for one-group (before/after) and treatment-vs-comparison designs, using the exact noncentral t distribution, with attrition |
| `designs` | Phased rollout: power in each window where waiting homes are the comparison |
| `dataspec` | The roster and readings a pilot must collect, and validators for both. Readings use the SEAR Lab RAID ledger format: one value per row, each labelled `measured`, `estimated` or `simulated` |
| `plan` | Renders an evaluation plan (Markdown) whose numbers come from the calculator |
| `priors` | Aggregate variance assumptions, each with its source. Ships one: the Green Warriors 2024 pilot |

## Inputs and outputs

- **Inputs:** the saving you want to detect, the spread of per-home savings (from a prior or your
  own data), and the design. For `check`, a roster or readings CSV you supply.
- **Outputs:** printed results, or a Markdown plan with `--out`. Nothing is written anywhere else.

## Data

**No household data is in this repository, and none should be added.** Pilot meter readings, bills
and addresses are covered by the study's IRB protocol and data agreement. The shipped prior holds
aggregate statistics only (number of homes, mean and standard deviation of savings, attrition).

## Tests

```bash
pytest
```

The power functions are checked against statsmodels to 1e-6 across designs and sample sizes, and the
numbers quoted to programs are pinned as known answers.

## Related tools

This is tool #2 of three planned with the North Texas center. Tool #1, a weather-normalized savings
engine built on OpenEEmeter/CalTRACK and ASHRAE Guideline 14, will import it. Tool #3, a measure
savings and bill calculator, shares its data contract.

## Licence and citation

MIT. See `LICENSE` and `CITATION.cff`.
