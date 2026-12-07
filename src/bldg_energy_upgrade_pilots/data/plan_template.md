# Evaluation plan: $program

**Measures:** $measures
**Design:** $design
**Evaluator:** SEAR Lab, University of Texas at Arlington (independent measurement and verification)

## How many homes

To detect a true saving of **$target%** of each home's electricity use, with **$power** power at a significance level of $alpha, this design needs **$enroll_total homes enrolled** ($enroll_treat retrofitted, $enroll_comp comparison), so that $n_treat + $n_comp finish the study.

That assumes per-home savings vary with a standard deviation of $sd percentage points and that $attrition of enrolled homes drop out (vacancy, new occupants, missing meters). Source: $prior_source

With the **$homes_available homes available**, that $verdict. At that size, the smallest saving it can reliably detect is about **$mde%**.

$sizes_table

## What is collected

**Readings:** at least $baseline_days days of interval or monthly meter data before the retrofit and $reporting_days days after it, for every home in both groups, plus outdoor temperature from one documented weather station. Readings use the SEAR Lab ledger format (one value per row, each labelled measured, estimated or simulated), so nothing is reported without saying what kind of number it is.

**Roster:** one row per home.

| Field | Required | Meaning |
|---|---|---|
$roster_table

## How savings are computed

1. Fit each home's baseline year to outdoor temperature (heating and cooling degree days), following the CalTRACK methods implemented in OpenEEmeter, and report the fit statistics ASHRAE Guideline 14 asks for.
2. Project the baseline onto the reporting year's weather. Savings are the projected minus the metered use, per home and per season (winter and summer separately: savings and comfort rebound move in opposite directions).
3. Compare treated homes with comparison homes over the same months (difference in differences), so weather and economy-wide changes cancel.
4. Report the median and the full range across homes as well as the mean, with a confidence interval, and flag homes with an occupancy change.

## What is reported

A short measurement and verification report: savings per home and in total (kWh and dollars at the homes' own rates), by season, with uncertainty; the comparison-group result; every value labelled measured, estimated or simulated; and the homes excluded, with the reason for each.

*Household data stays with the program and the evaluator under the study's data agreement and IRB protocol. Only aggregate results are published.*
