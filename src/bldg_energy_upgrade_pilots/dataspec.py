"""What a pilot must collect so its savings can be measured afterwards.

Two tables:

* the ROSTER, one row per home: pseudonymous id, arm, wave, dates, measures and
  the facts that decide whether a home's savings can be trusted (heating fuel,
  occupancy changes);
* the READINGS, in the SEAR Lab RAID ledger's long format, one value per row,
  with a ``quality`` label on every value. The column list and the three quality
  strings follow sear-labs/raid-ledger-baseline ``ledger.py`` (ENERGY_COLS), so
  pilot data joins the lab's other energy records without translation.

Nothing here touches household data. The validators read a table the user
supplies and report problems; they never copy it anywhere.
"""
from __future__ import annotations

import csv
from dataclasses import dataclass
from pathlib import Path

# Authority: sear-labs/raid-ledger-baseline, ledger.py, ENERGY_COLS (2026-10-13).
ENERGY_COLS = ["event_id", "device_id", "seq", "datetime_utc", "source_type",
               "source_id", "metric", "value", "unit", "quality", "notes"]
MEASURED, ESTIMATED, SIMULATED = "measured", "estimated", "simulated"
VALID_QUALITY = (MEASURED, ESTIMATED, SIMULATED)


@dataclass(frozen=True)
class Field:
    name: str
    required: bool
    meaning: str
    why: str


ROSTER_FIELDS = [
    Field("home_id", True, "pseudonymous id, never an address or account number",
          "IRB: the roster must be shareable with an evaluator without identifying anyone"),
    Field("arm", True, "treatment or comparison",
          "without a comparison group, weather and behavior changes are confounded with savings"),
    Field("wave", False, "rollout wave number (phased designs)", "defines who is the comparison in each window"),
    Field("install_start", True, "first day of retrofit work (YYYY-MM-DD)",
          "the baseline ends here; readings during installation are excluded"),
    Field("install_end", True, "last day of retrofit work (YYYY-MM-DD)", "the reporting period starts after this"),
    Field("measures", True, "semicolon-separated measures installed, e.g. attic_insulation;air_sealing;led",
          "lets savings be attributed and compared with deemed values"),
    Field("heating_fuel", True, "gas, electric_resistance, heat_pump, propane, other",
          "electricity savings in gas-heated homes are small and noisy; stratify or report separately"),
    Field("cooling", True, "central_ac, window_ac, heat_pump, none",
          "summer rebound (families finally cooling) depends on it"),
    Field("floor_area_sqft", False, "conditioned floor area", "normalizes savings across home sizes"),
    Field("occupancy_change", True, "yes/no: occupant moved in or out, or the home was vacant, during the study",
          "a vacancy reads as huge 'savings'; flag it and exclude or analyze separately"),
    Field("meter_type", True, "smart_15min, smart_hourly, monthly_bill", "decides which baseline method applies"),
    Field("weather_station", True, "NOAA/NWS station id used for normalization, e.g. KDFW",
          "weather normalization needs one documented station per home"),
]

READING_METRICS = {
    "energy_kwh": "electricity used in the interval (from the meter: measured)",
    "gas_ccf": "gas used in the billing period or day, in ccf (from the bill or meter: measured)",
    "gas_therm": "gas used in the billing period or day, in therms, for utilities that bill in therms",
    "propane_gal": "propane delivered to fill a tank to full (one row per delivery; off by default, outside Texas)",
    "heating_oil_gal": "heating oil delivered to fill a tank to full (one row per delivery)",
    "bill_usd": "amount billed, with fixed charges kept in notes",
    "outdoor_temp_f": "outdoor dry-bulb temperature from the weather station",
}

MIN_BASELINE_DAYS = 365
MIN_REPORTING_DAYS = 365


@dataclass(frozen=True)
class Problem:
    row: int          # 1-based data row; 0 for the header
    column: str
    message: str


def validate_readings(path: str | Path) -> list[Problem]:
    """Check a readings CSV against the ledger contract. Returns problems; empty means it passes."""
    problems: list[Problem] = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        cols = reader.fieldnames or []
        if cols != ENERGY_COLS:
            problems.append(Problem(0, "", f"columns must be exactly {ENERGY_COLS}, got {cols}"))
            return problems
        for i, row in enumerate(reader, start=1):
            if row["quality"] not in VALID_QUALITY:
                problems.append(Problem(i, "quality", f"must be one of {VALID_QUALITY}, got {row['quality']!r}"))
            if row["value"] != "":
                try:
                    float(row["value"])
                except ValueError:
                    if row["metric"] in READING_METRICS:
                        problems.append(Problem(i, "value", f"{row['metric']} must be numeric, got {row['value']!r}"))
            if not row["datetime_utc"].endswith("Z"):
                problems.append(Problem(i, "datetime_utc", "must be UTC ISO-8601 ending in Z"))
    return problems


def validate_roster(path: str | Path) -> list[Problem]:
    """Check a roster CSV: required columns present, arms valid, ids free of obvious identifiers."""
    problems: list[Problem] = []
    with open(path, newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        cols = set(reader.fieldnames or [])
        missing = [fld.name for fld in ROSTER_FIELDS if fld.required and fld.name not in cols]
        if missing:
            problems.append(Problem(0, "", f"missing required columns: {missing}"))
            return problems
        for i, row in enumerate(reader, start=1):
            if row["arm"] not in ("treatment", "comparison"):
                problems.append(Problem(i, "arm", f"must be treatment or comparison, got {row['arm']!r}"))
            hid = row["home_id"]
            if any(ch.isdigit() for ch in hid) and any(w in hid.lower() for w in (" st", " ave", " dr", " rd", " ln")):
                problems.append(Problem(i, "home_id", "looks like a street address; use a pseudonymous id"))
            if row["occupancy_change"].lower() not in ("yes", "no"):
                problems.append(Problem(i, "occupancy_change", "must be yes or no"))
    return problems
