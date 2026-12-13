"""Power and sample size, checked against an independent implementation (statsmodels).

The package's own formulas must agree with statsmodels' t-test power to 1e-6
across designs, sides and sample sizes. If they ever disagree, one of the two
is wrong, and these tests say so before a proposal quotes the number.
"""
import itertools
import math

import pytest
from statsmodels.stats.power import TTestIndPower, TTestPower

from bldg_energy_upgrade_pilots import achieved_power, get_prior, minimum_detectable_effect, phased_rollout, sample_size

SD = 10.6  # fixed spread for formula checks (the 0.2.0 prior); the shipped prior is tested below


@pytest.mark.parametrize("n", [3, 6, 11, 40])
@pytest.mark.parametrize("effect", [5.0, 10.0, 12.0])
@pytest.mark.parametrize("sided", [1, 2])
def test_one_group_matches_statsmodels(n, effect, sided):
    ours = achieved_power(effect, SD, n, design="one-group", sided=sided)
    ref = TTestPower().power(effect_size=effect / SD, nobs=n, alpha=0.05,
                             alternative="two-sided" if sided == 2 else "larger")
    assert ours == pytest.approx(ref, abs=1e-6)


@pytest.mark.parametrize("n", [4, 14, 19, 72])
@pytest.mark.parametrize("ratio", [1.0, 2.0])
@pytest.mark.parametrize("sided", [1, 2])
def test_two_group_matches_statsmodels(n, ratio, sided):
    ours = achieved_power(10.0, SD, n, design="two-group", ratio=ratio, sided=sided)
    ref = TTestIndPower().power(effect_size=10.0 / SD, nobs1=n, ratio=ratio, alpha=0.05,
                                alternative="two-sided" if sided == 2 else "larger")
    assert ours == pytest.approx(ref, abs=1e-6)


@pytest.mark.parametrize("design", ["one-group", "two-group"])
def test_sample_size_is_the_smallest_that_reaches_power(design):
    r = sample_size(10.0, SD, design=design)
    assert r.achieved >= 0.8
    assert achieved_power(10.0, SD, r.n_treat - 1, design=design) < 0.8


def test_known_answers_at_the_0_2_0_spread():
    # The 0.2.0 numbers (spread 10.6); kept as a regression check on the formulas.
    assert sample_size(10, SD).n_treat == 11
    assert sample_size(12, SD).n_treat == 9
    assert sample_size(5, SD).n_treat == 38
    two = sample_size(10, SD, design="two-group")
    assert (two.n_treat, two.n_comp) == (19, 19)
    assert sample_size(5, SD, design="two-group").n_treat == 72


def test_known_answers_from_the_shipped_green_warriors_prior():
    # A change here changes a proposal: these are what the kit quotes from 0.2.1 on.
    sd = get_prior("green_warriors_2024").sd_pct
    assert sample_size(10, sd).n_treat == 13
    assert sample_size(12, sd).n_treat == 10
    assert sample_size(5, sd).n_treat == 43
    two = sample_size(10, sd, design="two-group")
    assert (two.n_treat, two.n_comp) == (22, 22)
    assert sample_size(10, sd, design="two-group", attrition=0.143).enroll_total == 52
    assert sample_size(5, sd, design="two-group").n_treat == 83


def test_attrition_inflates_enrollment():
    r = sample_size(10, SD, design="two-group", attrition=0.143)
    assert r.enroll_treat == math.ceil(r.n_treat / (1 - 0.143))
    assert r.enroll_total > r.n_treat + r.n_comp


def test_mde_inverts_power():
    for n in (6, 20):
        e = minimum_detectable_effect(SD, n)
        assert achieved_power(e, SD, n) == pytest.approx(0.8, abs=1e-6)


def test_six_homes_cannot_detect_ten_percent():
    # The Green Warriors lesson, as an invariant: six homes detect only large savings.
    assert achieved_power(10, SD, 6) < 0.6
    assert minimum_detectable_effect(SD, 6) > 13


def test_power_rises_with_n_and_effect():
    ps = [achieved_power(10, SD, n) for n in range(3, 30)]
    assert all(b >= a for a, b in itertools.pairwise(ps))
    es = [achieved_power(e, SD, 10) for e in (2, 5, 10, 20)]
    assert all(b > a for a, b in itertools.pairwise(es))


def test_phased_rollout_windows():
    ws = phased_rollout([10, 10, 10], 10, SD)
    assert len(ws) == 2
    assert (ws[0].n_treat, ws[0].n_comp) == (10, 20)
    assert (ws[1].n_treat, ws[1].n_comp) == (20, 10)
    assert ws[0].power == pytest.approx(ws[1].power, abs=1e-12)  # same split, mirrored


def test_prior_ships_and_is_aggregate():
    gw = get_prior("green_warriors_2024")
    assert gw.sd_pct == 11.4 and gw.mean_pct == 12.2 and gw.n == 6 and gw.quality == "measured"


@pytest.mark.parametrize("bad", [{"sd": 0}, {"alpha": 1.5}, {"effect": 0}])
def test_rejects_bad_inputs(bad):
    kw = {"effect": 10, "sd": SD, "alpha": 0.05} | bad
    with pytest.raises(ValueError):
        sample_size(kw["effect"], kw["sd"], alpha=kw["alpha"])
