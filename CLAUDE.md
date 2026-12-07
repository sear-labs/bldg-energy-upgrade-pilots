# bldg-energy-upgrade-pilots conventions

The portable standard governs this repo. Read it before working here:
  https://github.com/sear-labs/code-standard    canonical - same from any machine
  a local clone, if you have one                faster; e.g. C:\Users\<you>\dev\repo\ops\code-standard

# Part 11 - This project specifically

**What it is.** Tool #2 of the North Texas center's Green Warriors tools: evaluation and pilot design
for home energy retrofits (sample size and power, comparison groups, phased rollout, data spec,
evaluation-plan template). Started 2026-12-07 by the Green Warriors chat, after Jones approved the
plan ("Good plan start").

**Archetype C (library).** Others will import it: tool #1 (the savings measurement engine) and the
measure calculator in tool #3. Real coverage, SemVer, `CHANGELOG.md`. No data tiers.

**The four axes (answered 2026-12-07):**
- Sensitivity: the code and the shipped priors are publishable. Pilot household data (meter reads,
  bills, addresses) is IRB-covered and NEVER enters this repo; `private/` is ignored for local copies.
  Priors are aggregate statistics only.
- Activity: actively developed, so git.
- Syncing folder: no. The clone lives in `dev\repo\projects\`, outside OneDrive.
- Writers: one machine (IE-132612).

**Remote: `sear-labs/bldg-energy-upgrade-pilots`, public** (Jones, 2026-12-07: "are these ready to be public? ... if so lets do it"). Name approved by Jones 2026-12-07 (relayed by the TES chat; was `retrofit-evaldesign`).
The name is now frozen. GitHub description "How many sites a pilot needs to detect a real saving"; topics building, energy-efficiency, measurement-and-verification, evaluation, pilot-design, statistical-power, sample-size, weatherization.

**One command:** `pytest` (after `pip install -e ".[dev]"`). statsmodels is a test-only oracle: the
power tests must agree with it to 1e-6.

**Data contract.** Readings follow the RAID ledger's long format: `ENERGY_COLS` and the three quality
strings (measured / estimated / simulated) from sear-labs/raid-ledger-baseline `ledger.py`. The DFW
GIS chat's savings engine (tool #3) uses the same three strings.

**Known limits (v0.1):** power assumes roughly normal per-home savings and equal variance in both arms;
no clustering (apartments in one building) and no stepped-wedge time effects yet.
