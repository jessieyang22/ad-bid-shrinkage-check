# ad-bid-shrinkage-check

How wrong is a keyword's conversion rate after 10, 30, or 100 clicks, and how much does shrinking it toward its campaign rate help? A held-out test on 16.5 million real ad impressions.

## Why this exists

[Laurence](https://laurence.com) (YC W26, New York) runs e-commerce ads, live on Amazon Sponsored Ads and DSP, with Meta in beta. Its [YC page](https://www.ycombinator.com/companies/laurence) says ad bidding today runs on "simple if-else rules that both break at scale and ignore stochasticity," and that Laurence instead calculates "expected profit per click from margin, conversion rates, and CPCs." Founders are Matthew Chen (CEO, previously built the Data Science Agent at Google) and Leo Gierhake (CTO, previously a researcher at Jump Trading), per the [YC page](https://www.ycombinator.com/companies/laurence) and the [company site](https://laurence.com).

Expected profit per click needs a conversion rate for every keyword, and most keywords have few clicks. This repo measures, on public data, how much that matters and how much a simple fix buys back. It does not use or test Laurence's product.

## Data

[Criteo Attribution Modeling for Bidding Dataset](https://huggingface.co/datasets/criteo/criteo-attribution-dataset) (Diemert, Meynet, Galland, Lefortier, [AdKDD 2017](https://arxiv.org/abs/1707.06409)), CC BY-NC-SA 4.0. It is 16,468,027 display impressions over 31 days from 675 campaigns, with click, conversion, and attribution labels. Data is not committed here. `src/fetch.py` downloads it.

Setup, all of it in `src/build_panel.py`
- Only clicked impressions are used. A conversion is `attribution == 1` (a post-click conversion credited to the channel), the closest match to an Amazon "order" on a click.
- A segment is campaign x `cat2`, a keyword-sized slice (median 117 clicks over the month). `cat1` and `cat3` are run as robustness checks.
- Train is days 0 to 14, test is days 15 to 30. A segment is scored only if it has at least 100 test clicks.
- For each segment we take its first n train clicks (n = 10, 20, 30, 50, 100, 200) and estimate its conversion rate three ways.
  1. Raw rate, conversions / clicks.
  2. Campaign rate only, from the campaign's other segments.
  3. Shrunk rate, (conversions + k x campaign rate) / (clicks + k), where the prior strength k is fitted on train data only by beta-binomial maximum likelihood.
- Error is squared error against the segment's true test-period rate. Test rates are noisy too, so the per-segment binomial noise is subtracted (`noise_corrected_mse`, unbiased, checked in the tests). Main numbers weight segments by test clicks, and a 1,000-draw bootstrap over segments gives the 95% interval.

## Results

Main panel (campaign x cat2): 1129 segments in 653 campaigns, 2,965,161 test clicks, test conversion rate 7.3%.

| clicks seen | RMSE raw (pp) | RMSE shrunk (pp) | MSE cut vs raw | 95% CI | MSE cut, equal weight |
|---|---|---|---|---|---|
| 10 | 8.92 | 7.021 | 38.0% | -3.0% to 64.4% | 58.8% |
| 30 | 6.454 | 5.585 | 25.1% | 2.0% to 43.4% | 34.3% |
| 100 | 4.44 | 4.1 | 14.7% | -1.1% to 24.0% | 13.3% |
| 200 | 3.489 | 3.311 | 9.9% | 0.4% to 17.1% | 8.2% |

What that says
1. **At 30 clicks a raw conversion rate is off by about 6.5 points** (RMSE 6.454 pp) on a base rate of 7.3%. The error is as big as the thing being measured.
2. **Shrinking toward the campaign rate cuts squared error by 25.1% at 30 clicks** (95% CI 2.0% to 43.4%). The fitted prior is worth about 15.5 clicks, so a segment's own data outweighs the campaign rate after roughly 15 clicks.
3. **The campaign rate alone is worse than either** (RMSE 9.225 pp at 30 clicks). Segments really do differ, so pooling everything throws away signal. The gain comes from blending.
4. **The gain fades with data** (9.9% at 200 clicks), which is the expected pattern and a sanity check on the method.

The same pattern holds on the other two segment definitions. At 10 clicks the MSE cut is 48.8% on campaign x cat1 (95% CI 38.7% to 56.8%, 2800 segments) and 48.9% on campaign x cat3 (95% CI 37.0% to 59.4%, 1293 segments). Full tables are in `results/summary.md`.

### The "pause after N clicks with zero orders" rule

A common if-else rule pauses a keyword once it has N clicks and no conversions. Because the Criteo campaigns kept running, we can see what those segments did next. "Good" means the segment's test-period conversion rate was at or above its campaign's rate.

- At 30 clicks the rule would pause 354 of 1109 segments. Most deserved it, with a test conversion rate of 2.57% vs 7.31% for all segments. But **45 of them (12.7%) converted at or above their campaign rate over the next 16 days**, and those 45 held 9,502 test conversions, 4.4% of all test-period conversions.
- At 50 clicks the rule pauses 233 and 20 (8.6%) of those were good.
- A Bayesian pause rule (pause only if P(true rate < half the campaign rate) > 0.9 under the fitted prior) almost never fires before 50 clicks. At 50 clicks on campaign x cat1 it pauses 356 segments with 29 (8.1%) good, vs 844 paused and 106 (12.6%) good for the zero-conversion rule. It trades fewer pauses for fewer wrong ones. On the small main panel it fires only 7 times at 50 clicks, too few to say much.

## How to run

```
pip install pandas numpy scipy pyarrow pytest
python3 src/fetch.py          # 623 MB download, about 1 minute
python3 src/build_panel.py    # per-segment panels
python3 src/run.py            # results/results.json + results/summary.md
python3 -m pytest -q tests    # 9 unit tests
python3 check_readme.py       # every README number matches results.json
```

## Limits

- This is display retargeting on Criteo, not Amazon search. Conversion rates, segment sizes, and spreads will differ. The statistics of estimating a rate from a few clicks carry over, the exact percentages do not.
- Criteo's `cost` field is transformed, so there are no dollar figures here. A natural next step is to plug the shrunk rate into a margin x rate minus CPC bid and score profit.
- Segment identity is an anonymized category, a stand-in for a keyword or ASIN.
- Click weighting lets a few huge segments dominate, which is why the main-panel intervals are wide at 10 and 20 clicks. Equal-weight cuts are shown next to them.
- One train/test split. A rolling split would give a tighter read.
