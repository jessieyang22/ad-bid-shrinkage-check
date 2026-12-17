"""Score CVR estimators on held-out days and test the zero-conversion pause rule.

Writes results/results.json and results/summary.md.
"""
import json
import sys
from pathlib import Path
import numpy as np
import pandas as pd
from scipy.stats import beta as beta_dist

sys.path.insert(0, str(Path(__file__).resolve().parent))
from estimators import raw_rate, fit_kappa, shrunk_rate, noise_corrected_mse  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
MIN_TEST_CLICKS = 100
BUDGETS = [10, 20, 30, 50, 100, 200]
PAUSE_BUDGETS = [20, 30, 50]
N_BOOT = 1000
PARENT_PSEUDO = 50
SEED = 7


def prep(panel):
    p = panel.copy()
    rest_clicks = p.camp_train_clicks - p.train_clicks
    rest_conv = p.camp_train_conv - p.train_conv
    glob = p.train_conv.sum() / p.train_clicks.sum()
    # campaign rate from the campaign's OTHER segments (so the prior never sees the unit's own
    # clicks), smoothed with PARENT_PSEUDO pseudo-clicks at the global rate so it is never 0
    p["parent"] = (rest_conv + PARENT_PSEUDO * glob) / (rest_clicks + PARENT_PSEUDO)
    p = p[p.test_clicks >= MIN_TEST_CLICKS].copy()
    p["test_rate"] = p.test_conv / p.test_clicks
    return p


def score_budget(p, n, rng):
    d = p[p.train_clicks >= n]
    conv, clicks = d[f"conv_at_{n}"].to_numpy(float), np.full(len(d), float(n))
    kappa = fit_kappa(conv, clicks, d.parent)
    preds = {
        "raw": raw_rate(conv, clicks),
        "campaign_only": d.parent.to_numpy(),
        "shrunk": shrunk_rate(conv, clicks, d.parent, kappa),
    }
    w = d.test_clicks.to_numpy(float)
    tc, tn = d.test_conv.to_numpy(float), d.test_clicks.to_numpy(float)
    mse = {k: noise_corrected_mse(v, tc, tn, w) for k, v in preds.items()}
    mse_eq = {k: noise_corrected_mse(v, tc, tn) for k, v in preds.items()}
    # bootstrap the relative MSE cut of shrunk vs raw over units
    idx = np.arange(len(d))
    cuts = []
    for _ in range(N_BOOT):
        b = rng.choice(idx, len(idx))
        r = noise_corrected_mse(preds["raw"][b], tc[b], tn[b], w[b])
        s = noise_corrected_mse(preds["shrunk"][b], tc[b], tn[b], w[b])
        cuts.append(1 - s / r)
    return {
        "n_clicks": n, "units": int(len(d)), "kappa": round(kappa, 1),
        "rmse_pp": {k: round(100 * np.sqrt(max(v, 0)), 3) for k, v in mse.items()},
        "mse_cut_shrunk_vs_raw_pct": round(100 * (1 - mse["shrunk"] / mse["raw"]), 1),
        "mse_cut_ci95": [round(100 * np.percentile(cuts, 2.5), 1), round(100 * np.percentile(cuts, 97.5), 1)],
        "mse_cut_shrunk_vs_campaign_pct": round(100 * (1 - mse["shrunk"] / mse["campaign_only"]), 1),
        "rmse_pp_equal_weight": {k: round(100 * np.sqrt(max(v, 0)), 3) for k, v in mse_eq.items()},
        "mse_cut_equal_weight_pct": round(100 * (1 - mse_eq["shrunk"] / mse_eq["raw"]), 1),
    }


def pause_rule(p, n):
    """Rule: pause a segment after n clicks with zero conversions.
    'Good' = its test-period CVR is at or above its campaign's rate."""
    d = p[p.train_clicks >= n].copy()
    conv = d[f"conv_at_{n}"].to_numpy(float)
    kappa = fit_kappa(conv, np.full(len(d), float(n)), d.parent)
    good = d.test_rate >= d.parent
    zero = conv == 0
    # Bayesian alternative: pause only if P(true CVR < half the campaign rate) > 0.9
    a = kappa * d.parent + conv
    b = kappa * (1 - d.parent) + (n - conv)
    p_bad = beta_dist.cdf(0.5 * d.parent, a, b)
    bayes = p_bad > 0.9
    out = {"n_clicks": n, "units": int(len(d)), "base_good_pct": round(100 * good.mean(), 1)}
    for name, mask in [("zero_conv_rule", zero), ("bayes_rule", bayes)]:
        out[name] = {
            "paused": int(mask.sum()),
            "paused_good": int((mask & good).sum()),
            "paused_good_pct": round(100 * (mask & good).sum() / max(mask.sum(), 1), 1),
            "paused_test_conv": int(d.test_conv[mask].sum()),
            "paused_test_clicks": int(d.test_clicks[mask].sum()),
            "paused_test_cvr_pct": round(100 * d.test_conv[mask].sum() / max(d.test_clicks[mask].sum(), 1), 2),
            "paused_good_test_conv": int(d.test_conv[mask & good].sum()),
            "paused_good_share_of_test_conv_pct": round(100 * d.test_conv[mask & good].sum() / d.test_conv.sum(), 1),
        }
    out["all_test_cvr_pct"] = round(100 * d.test_conv.sum() / d.test_clicks.sum(), 2)
    return out


def run(panel_path):
    rng = np.random.default_rng(SEED)
    p = prep(pd.read_parquet(panel_path))
    return {
        "panel": panel_path.name, "eval_units": int(len(p)),
        "eval_campaigns": int(p.campaign.nunique()),
        "eval_test_clicks": int(p.test_clicks.sum()),
        "test_cvr_pct": round(100 * p.test_conv.sum() / p.test_clicks.sum(), 2),
        "budgets": [score_budget(p, n, rng) for n in BUDGETS],
        "pause": [pause_rule(p, n) for n in PAUSE_BUDGETS],
    }


def summary_md(res):
    lines = []
    for r in res:
        lines.append(f"## {r['panel']}  ({r['eval_units']} segments, {r['eval_campaigns']} campaigns, "
                     f"{r['eval_test_clicks']:,} test clicks, test CVR {r['test_cvr_pct']}%)\n")
        lines.append("| clicks seen | segments | prior strength | RMSE raw (pp) | RMSE campaign only (pp) | RMSE shrunk (pp) | MSE cut vs raw | 95% CI | MSE cut, equal weight |")
        lines.append("|---|---|---|---|---|---|---|---|---|")
        for b in r["budgets"]:
            m = b["rmse_pp"]
            lines.append(f"| {b['n_clicks']} | {b['units']} | {b['kappa']} | {m['raw']} | {m['campaign_only']} | {m['shrunk']} | "
                         f"{b['mse_cut_shrunk_vs_raw_pct']}% | {b['mse_cut_ci95'][0]}% to {b['mse_cut_ci95'][1]}% | {b['mse_cut_equal_weight_pct']}% |")
        lines.append("\n| clicks seen | rule | paused | paused but good | test conversions in paused-but-good | test CVR of paused | test CVR all |")
        lines.append("|---|---|---|---|---|---|---|")
        for q in r["pause"]:
            for name in ["zero_conv_rule", "bayes_rule"]:
                z = q[name]
                lines.append(f"| {q['n_clicks']} | {name} | {z['paused']} | {z['paused_good']} ({z['paused_good_pct']}%) | {z['paused_good_test_conv']:,} | "
                             f"{z['paused_test_cvr_pct']}% | {q['all_test_cvr_pct']}% |")
        lines.append("")
    return "\n".join(lines)


if __name__ == "__main__":
    panels = [ROOT / "data" / "panel.parquet", ROOT / "data" / "panel_cat1.parquet", ROOT / "data" / "panel_cat3.parquet"]
    res = [run(pp) for pp in panels if pp.exists()]
    (ROOT / "results" / "results.json").write_text(json.dumps(res, indent=2))
    (ROOT / "results" / "summary.md").write_text(summary_md(res))
    print(summary_md(res))
