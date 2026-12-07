"""Data spec validators, the plan renderer and the command line, on synthetic data only."""
import csv
import re

from bldg_energy_upgrade_pilots import get_prior, render_plan
from bldg_energy_upgrade_pilots.__main__ import main
from bldg_energy_upgrade_pilots.dataspec import ENERGY_COLS, ROSTER_FIELDS, validate_readings, validate_roster


def _write(path, cols, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)
    return path


def _reading(**kw):
    base = {"event_id": "e1", "device_id": "meter-A", "seq": "1", "datetime_utc": "2025-01-01T06:00:00Z",
                "source_type": "meter", "source_id": "H01", "metric": "energy_kwh", "value": "1.25", "unit": "kWh",
                "quality": "measured", "notes": ""}
    return base | kw


def _home(**kw):
    base = {f.name: "" for f in ROSTER_FIELDS} | {
        "home_id": "H01", "arm": "treatment", "install_start": "2024-08-01", "install_end": "2024-08-15",
        "measures": "attic_insulation;air_sealing", "heating_fuel": "gas", "cooling": "window_ac",
        "occupancy_change": "no", "meter_type": "smart_15min", "weather_station": "KDFW"}
    return base | kw


def test_contract_matches_the_lab_ledger():
    # Authority: sear-labs/raid-ledger-baseline ledger.py. Changing this breaks joins with lab data.
    assert ENERGY_COLS == ["event_id", "device_id", "seq", "datetime_utc", "source_type",
                           "source_id", "metric", "value", "unit", "quality", "notes"]


def test_good_readings_pass(tmp_path):
    p = _write(tmp_path / "r.csv", ENERGY_COLS, [_reading(), _reading(seq="2", quality="estimated")])
    assert validate_readings(p) == []


def test_bad_readings_are_caught(tmp_path):
    p = _write(tmp_path / "r.csv", ENERGY_COLS, [_reading(quality="guessed"), _reading(value="lots"),
                                                 _reading(datetime_utc="2025-01-01 06:00")])
    cols = {pr.column for pr in validate_readings(p)}
    assert cols == {"quality", "value", "datetime_utc"}


def test_wrong_columns_fail_fast(tmp_path):
    p = _write(tmp_path / "r.csv", ["time", "kwh"], [{"time": "x", "kwh": "1"}])
    probs = validate_readings(p)
    assert len(probs) == 1 and probs[0].row == 0


def test_roster_checks(tmp_path):
    good = _write(tmp_path / "ok.csv", [f.name for f in ROSTER_FIELDS], [_home(), _home(home_id="H02", arm="comparison")])
    assert validate_roster(good) == []
    bad = _write(tmp_path / "bad.csv", [f.name for f in ROSTER_FIELDS],
                 [_home(arm="control"), _home(home_id="1234 Main St"), _home(occupancy_change="maybe")])
    assert {pr.column for pr in validate_roster(bad)} == {"arm", "home_id", "occupancy_change"}


def test_plan_numbers_come_from_the_calculator():
    text = render_plan(program="Test pilot", measures="attic insulation", homes_available=60,
                       prior=get_prior("green_warriors_2024"), target_effect=10, design="two-group")
    assert "$" not in re.sub(r"\$[0-9]", "", text), "an unfilled template placeholder survived"
    assert "**46 homes enrolled**" in text  # 23 + 23 at 14.3% attrition for 19 + 19 finishing
    assert "is enough" in text


def test_cli_size_and_check(tmp_path, capsys):
    assert main(["size", "--effect", "10", "--design", "two-group"]) == 0
    assert "19 treated + 19 comparison" in capsys.readouterr().out
    bad = _write(tmp_path / "r.csv", ENERGY_COLS, [_reading(quality="nope")])
    assert main(["check", "readings", str(bad)]) == 1
