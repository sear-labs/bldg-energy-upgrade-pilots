# Changelog

All notable changes to this project. Versions follow SemVer; the public API is everything exported
from `bldg_energy_upgrade_pilots/__init__.py` and the command line.

## 0.2.1 - 2026-12-13

- Corrected the Green Warriors prior: mean 12.2% (was 8.0%), spread 11.4 points (was 10.6), from a
  re-analysis whose code exists. 0.2.0's values came from an analysis whose script was lost, and its
  stated data period (Apr 2024-Mar 2026) was wrong: the before period is Aug 2023-Jul 2024 (bills and
  smart meter), the after period Nov 2024-Oct 2025. The notes give the method and its caveats.
- Sizing from this prior rises about 15%: a 10% saving with a comparison group now needs 22 + 22
  finishing homes (was 19 + 19), 52 enrolled at 14% attrition (was 46).

## 0.2.0 - 2026-12-07

- Data spec: `gas_therm` reading for utilities that bill gas in therms; `gas_ccf` may be a bill or a meter read.
- Data spec: `propane_gal` and `heating_oil_gal` for heating fuel delivered to a tank (fill-to-full deliveries).
- Green Warriors prior notes: gas bills were collected before the retrofit only, so the prior is electricity;
  the bills show gas heating in four of the six occupied homes, one all-electric, one incomplete record.

## 0.1.0 - 2026-12-07

First version. Developed under the working name `retrofit-evaldesign`; renamed before the first push.

- Power, sample size and minimum detectable effect for one-group and two-group designs (exact
  noncentral t), with attrition and unequal allocation.
- Phased rollout windows.
- Pilot data spec: roster fields and RAID-ledger readings, with validators.
- Evaluation plan renderer (Markdown template, computed numbers).
- Green Warriors 2024 prior (aggregate only).
- Command line: `size`, `mde`, `phased`, `plan`, `check`.
