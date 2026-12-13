# Evaluation plan: Example: South Dallas weatherization, second round

**Measures:** attic insulation, air sealing, LED lighting
**Design:** two group
**Evaluator:** SEAR Lab, University of Texas at Arlington (independent measurement and verification)

## How many homes

To detect a true saving of **10%** of each home's electricity use, with **80%** power at a significance level of 0.05, this design needs **52 homes enrolled** (26 retrofitted, 26 comparison), so that 22 + 22 finish the study.

That assumes per-home savings vary with a standard deviation of 11.4 percentage points and that 14% of enrolled homes drop out (vacancy, new occupants, missing meters). Source: Green Warriors 2024 South Dallas weatherization pilot (City of Dallas OEQS sponsor; Southern Dallas Progress CDC delivery partner; SEAR Lab, UT Arlington). Six occupied homes. Before the retrofit: Aug 2023-Jul 2024, utility bills and smart-meter data; after: Nov 2024-Oct 2025, smart-meter data. SEAR Lab re-analysis 2026-12.

With the **60 homes available**, that is enough. At that size, the smallest saving it can reliably detect is about **9.2%**.

| Saving to detect | Before/after, one group | Treatment vs comparison |
|---|---|---|
| 5% | enroll 51 (43 finishing) | enroll 97 + 97 (83 + 83 finishing) |
| 10% | enroll 16 (13 finishing) | enroll 26 + 26 (22 + 22 finishing) |
| 15% | enroll 9 (7 finishing) | enroll 13 + 13 (11 + 11 finishing) |
| 20% | enroll 6 (5 finishing) | enroll 9 + 9 (7 + 7 finishing) |

## What is collected

**Readings:** at least 365 days of interval or monthly meter data before the retrofit and 365 days after it, for every home in both groups, plus outdoor temperature from one documented weather station. Readings use the SEAR Lab ledger format (one value per row, each labelled measured, estimated or simulated), so nothing is reported without saying what kind of number it is.

**Roster:** one row per home.

| Field | Required | Meaning |
|---|---|---|
| `home_id` | yes | pseudonymous id, never an address or account number |
| `arm` | yes | treatment or comparison |
| `wave` | no | rollout wave number (phased designs) |
| `install_start` | yes | first day of retrofit work (YYYY-MM-DD) |
| `install_end` | yes | last day of retrofit work (YYYY-MM-DD) |
| `measures` | yes | semicolon-separated measures installed, e.g. attic_insulation;air_sealing;led |
| `heating_fuel` | yes | gas, electric_resistance, heat_pump, propane, other |
| `cooling` | yes | central_ac, window_ac, heat_pump, none |
| `floor_area_sqft` | no | conditioned floor area |
| `occupancy_change` | yes | yes/no: occupant moved in or out, or the home was vacant, during the study |
| `meter_type` | yes | smart_15min, smart_hourly, monthly_bill |
| `weather_station` | yes | NOAA/NWS station id used for normalization, e.g. KDFW |

## How savings are computed

1. Fit each home's baseline year to outdoor temperature (heating and cooling degree days), following the CalTRACK methods implemented in OpenEEmeter, and report the fit statistics ASHRAE Guideline 14 asks for.
2. Project the baseline onto the reporting year's weather. Savings are the projected minus the metered use, per home and per season (winter and summer separately: savings and comfort rebound move in opposite directions).
3. Compare treated homes with comparison homes over the same months (difference in differences), so weather and economy-wide changes cancel.
4. Report the median and the full range across homes as well as the mean, with a confidence interval, and flag homes with an occupancy change.

## What is reported

A short measurement and verification report: savings per home and in total (kWh and dollars at the homes' own rates), by season, with uncertainty; the comparison-group result; every value labelled measured, estimated or simulated; and the homes excluded, with the reason for each.

*Household data stays with the program and the evaluator under the study's data agreement and IRB protocol. Only aggregate results are published.*
