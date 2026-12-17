"""Check that every result number quoted in README.md matches results/results.json."""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
readme = (ROOT / "README.md").read_text()
res = {r["panel"]: r for r in json.loads((ROOT / "results" / "results.json").read_text())}
main, c1, c3 = res["panel.parquet"], res["panel_cat1.parquet"], res["panel_cat3.parquet"]
B = lambda r, n: next(b for b in r["budgets"] if b["n_clicks"] == n)
P = lambda r, n: next(p for p in r["pause"] if p["n_clicks"] == n)

checks = [
    (f"{main['eval_units']} segments in {main['eval_campaigns']} campaigns", None),
    (f"{main['eval_test_clicks']:,} test clicks", None),
    (f"test conversion rate {main['test_cvr_pct']}%", None),
    (f"(RMSE {B(main,30)['rmse_pp']['raw']} pp)", None),
    (f"cuts squared error by {B(main,30)['mse_cut_shrunk_vs_raw_pct']}% at 30 clicks", None),
    (f"(95% CI {B(main,30)['mse_cut_ci95'][0]}% to {B(main,30)['mse_cut_ci95'][1]}%)", None),
    (f"worth about {B(main,30)['kappa']} clicks", None),
    (f"(RMSE {B(main,30)['rmse_pp']['campaign_only']} pp at 30 clicks)", None),
    (f"({B(main,200)['mse_cut_shrunk_vs_raw_pct']}% at 200 clicks)", None),
    (f"MSE cut is {B(c1,10)['mse_cut_shrunk_vs_raw_pct']}% on campaign x cat1 (95% CI {B(c1,10)['mse_cut_ci95'][0]}% to {B(c1,10)['mse_cut_ci95'][1]}%, {c1['eval_units']} segments)", None),
    (f"{B(c3,10)['mse_cut_shrunk_vs_raw_pct']}% on campaign x cat3 (95% CI {B(c3,10)['mse_cut_ci95'][0]}% to {B(c3,10)['mse_cut_ci95'][1]}%, {c3['eval_units']} segments)", None),
]
for n in [10, 30, 100, 200]:
    b = B(main, n)
    checks.append((f"| {n} | {b['rmse_pp']['raw']} | {b['rmse_pp']['shrunk']} | {b['mse_cut_shrunk_vs_raw_pct']}% | "
                   f"{b['mse_cut_ci95'][0]}% to {b['mse_cut_ci95'][1]}% | {b['mse_cut_equal_weight_pct']}% |", None))
z30, z50 = P(main, 30), P(main, 50)
zr = z30["zero_conv_rule"]
checks += [
    (f"pause {zr['paused']} of {z30['units']} segments", None),
    (f"test conversion rate of {zr['paused_test_cvr_pct']}% vs {z30['all_test_cvr_pct']}%", None),
    (f"{zr['paused_good']} of them ({zr['paused_good_pct']}%) converted", None),
    (f"those {zr['paused_good']} held {zr['paused_good_test_conv']:,} test conversions, {zr['paused_good_share_of_test_conv_pct']}% of all", None),
    (f"pauses {z50['zero_conv_rule']['paused']} and {z50['zero_conv_rule']['paused_good']} ({z50['zero_conv_rule']['paused_good_pct']}%)", None),
    (f"it fires only {z50['bayes_rule']['paused']} times at 50 clicks", None),
]
q = P(c1, 50)
checks.append((f"pauses {q['bayes_rule']['paused']} segments with {q['bayes_rule']['paused_good']} ({q['bayes_rule']['paused_good_pct']}%) good, "
               f"vs {q['zero_conv_rule']['paused']} paused and {q['zero_conv_rule']['paused_good']} ({q['zero_conv_rule']['paused_good_pct']}%) good", None))

bad = [s for s, _ in checks if s not in readme]
for s, _ in checks:
    print(("OK   " if s not in bad else "FAIL ") + s)
print(f"{len(checks) - len(bad)}/{len(checks)} README numbers match results.json")
sys.exit(1 if bad else 0)
