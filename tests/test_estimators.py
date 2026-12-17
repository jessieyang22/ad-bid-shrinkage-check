import sys
from pathlib import Path
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))
from estimators import raw_rate, threshold_rule, fit_kappa, shrunk_rate, noise_corrected_mse, beta_binom_loglik  # noqa: E402
import build_panel  # noqa: E402


def test_raw_rate_handles_zero_clicks():
    r = raw_rate([1, 0], [10, 0])
    assert r[0] == 0.1 and np.isnan(r[1])


def test_threshold_rule_switches_at_min_clicks():
    r = threshold_rule([3, 3], [29, 30], [0.5, 0.5], min_clicks=30)
    assert r[0] == 0.5 and r[1] == 0.1


def test_shrunk_rate_is_between_raw_and_prior():
    s = shrunk_rate(0, 20, 0.08, 15.0)
    assert 0 < s < 0.08
    assert np.isclose(shrunk_rate(4, 20, 0.2, 1e9), 0.2)
    assert np.isclose(shrunk_rate(4, 20, 0.2, 0.0), 0.2)  # raw is 0.2 too


def test_fit_kappa_recovers_simulated_prior_strength():
    rng = np.random.default_rng(0)
    true_kappa, m, n = 20.0, 0.08, 50
    p = rng.beta(true_kappa * m, true_kappa * (1 - m), 20000)
    conv = rng.binomial(n, p)
    k = fit_kappa(conv, np.full_like(conv, n), np.full(len(conv), m))
    assert 15 < k < 27


def test_fit_kappa_large_when_no_spread():
    rng = np.random.default_rng(1)
    conv = rng.binomial(50, 0.08, 20000)
    k = fit_kappa(conv, np.full_like(conv, 50), np.full(len(conv), 0.08))
    assert k > 1000


def test_loglik_higher_at_true_kappa():
    rng = np.random.default_rng(2)
    p = rng.beta(2, 18, 5000)
    conv = rng.binomial(40, p)
    args = (conv, np.full_like(conv, 40), np.full(len(conv), 0.1))
    assert beta_binom_loglik(20, *args) > beta_binom_loglik(2000, *args)


def test_noise_corrected_mse_is_unbiased():
    rng = np.random.default_rng(3)
    p = rng.uniform(0.02, 0.2, 20000)
    n = rng.integers(100, 1000, 20000)
    tc = rng.binomial(n, p)
    pred = p + 0.01
    est = noise_corrected_mse(pred, tc, n)
    assert abs(est - 1e-4) < 2e-5


def test_shrinkage_beats_raw_on_simulated_segments():
    rng = np.random.default_rng(4)
    m, kappa, n = 0.07, 15.0, 20
    p = rng.beta(kappa * m, kappa * (1 - m), 5000)
    conv = rng.binomial(n, p)
    raw = raw_rate(conv, np.full(5000, n))
    sh = shrunk_rate(conv, n, m, fit_kappa(conv, np.full(5000, n), np.full(5000, m)))
    assert np.mean((sh - p) ** 2) < 0.8 * np.mean((raw - p) ** 2)


def test_build_panel_counts_first_n_clicks():
    rows = []
    # campaign 1, segment A: 30 clicks in train, conversions at clicks 5 and 25, 120 test clicks
    for i in range(30):
        rows.append(dict(timestamp=i, campaign=1, attribution=int(i in (4, 24)), click=1, cat1=0, cat2="A", cat3=0))
    for i in range(120):
        rows.append(dict(timestamp=20 * 86400 + i, campaign=1, attribution=int(i < 6), click=1, cat1=0, cat2="A", cat3=0))
    c = pd.DataFrame(rows)
    c["day"] = (c.timestamp // 86400).astype(int)
    p = build_panel.build(c, "cat2")
    r = p.iloc[0]
    assert r.train_clicks == 30 and r.train_conv == 2
    assert r.conv_at_10 == 1 and r.conv_at_20 == 1 and r.conv_at_30 == 2
    assert np.isnan(r.conv_at_50)
    assert r.test_clicks == 120 and r.test_conv == 6
