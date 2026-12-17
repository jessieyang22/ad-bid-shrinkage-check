"""Conversion-rate estimators for small click samples.

Every function here is pure (numpy in, numpy out) so the tests can check them
without the Criteo file.
"""
import numpy as np
from scipy.special import betaln
from scipy.optimize import minimize_scalar


def raw_rate(conv, clicks):
    """Observed conversions / clicks. This is what a plain dashboard shows."""
    conv = np.asarray(conv, float)
    clicks = np.asarray(clicks, float)
    return np.where(clicks > 0, conv / np.maximum(clicks, 1), np.nan)


def threshold_rule(conv, clicks, parent_rate, min_clicks=30):
    """Common if-else rule: trust the unit's own rate only after min_clicks,
    otherwise fall back to the parent (campaign) rate."""
    own = raw_rate(conv, clicks)
    return np.where(np.asarray(clicks) >= min_clicks, own, np.asarray(parent_rate, float))


def beta_binom_loglik(kappa, conv, clicks, prior_mean):
    """Log marginal likelihood of conv ~ BetaBinomial(clicks, kappa*m, kappa*(1-m)),
    dropping the binomial coefficient (constant in kappa)."""
    m = np.clip(np.asarray(prior_mean, float), 1e-6, 1 - 1e-6)
    a, b = kappa * m, kappa * (1 - m)
    conv = np.asarray(conv, float)
    clicks = np.asarray(clicks, float)
    return float(np.sum(betaln(a + conv, b + clicks - conv) - betaln(a, b)))


def fit_kappa(conv, clicks, prior_mean, lo=0.1, hi=1e5):
    """Prior strength (pseudo-clicks) that maximizes the marginal likelihood."""
    f = lambda lk: -beta_binom_loglik(np.exp(lk), conv, clicks, prior_mean)
    r = minimize_scalar(f, bounds=(np.log(lo), np.log(hi)), method="bounded")
    return float(np.exp(r.x))


def shrunk_rate(conv, clicks, prior_mean, kappa):
    """Posterior mean under a Beta(kappa*m, kappa*(1-m)) prior."""
    conv = np.asarray(conv, float)
    clicks = np.asarray(clicks, float)
    m = np.asarray(prior_mean, float)
    return (conv + kappa * m) / (clicks + kappa)


def noise_corrected_mse(pred, test_conv, test_clicks, weights=None):
    """Weighted mean squared error against the true test-period rate.

    The observed test rate y = test_conv/test_clicks is itself noisy. Since
    E[(pred - y)^2] = (pred - p)^2 + p(1-p)/n and y(1-y)/(n-1) is unbiased for
    p(1-p)/n, subtracting it gives an unbiased estimate of (pred - p)^2.
    """
    pred = np.asarray(pred, float)
    n = np.asarray(test_clicks, float)
    y = np.asarray(test_conv, float) / n
    w = np.ones_like(pred) if weights is None else np.asarray(weights, float)
    per_unit = (pred - y) ** 2 - y * (1 - y) / (n - 1)
    return float(np.sum(w * per_unit) / np.sum(w))
