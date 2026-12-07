"""Variance assumptions for sizing a pilot, with where each came from.

The values live in ``data/priors.json`` (configuration outside code). Each
entry is an AGGREGATE statistic. Household-level data never ships with this
package: the pilots these come from are IRB-covered.
"""
from __future__ import annotations

import json
from dataclasses import dataclass
from importlib import resources


@dataclass(frozen=True)
class Prior:
    key: str
    metric: str
    n: int
    mean_pct: float
    sd_pct: float
    attrition: float
    quality: str
    source: str
    notes: str


def load_priors() -> dict[str, Prior]:
    raw = json.loads(resources.files("bldg_energy_upgrade_pilots").joinpath("data/priors.json").read_text(encoding="utf-8"))
    return {k: Prior(key=k, **v) for k, v in raw["priors"].items()}


def get_prior(key: str) -> Prior:
    priors = load_priors()
    if key not in priors:
        raise KeyError(f"unknown prior {key!r}; available: {sorted(priors)}")
    return priors[key]
