## panel.parquet  (1129 segments, 653 campaigns, 2,965,161 test clicks, test CVR 7.3%)

| clicks seen | segments | prior strength | RMSE raw (pp) | RMSE campaign only (pp) | RMSE shrunk (pp) | MSE cut vs raw | 95% CI | MSE cut, equal weight |
|---|---|---|---|---|---|---|---|---|
| 10 | 1123 | 12.7 | 8.92 | 9.227 | 7.021 | 38.0% | -3.0% to 64.4% | 58.8% |
| 20 | 1116 | 15.1 | 7.108 | 9.224 | 6.147 | 25.2% | -9.6% to 50.2% | 43.0% |
| 30 | 1109 | 15.5 | 6.454 | 9.225 | 5.585 | 25.1% | 2.0% to 43.4% | 34.3% |
| 50 | 1087 | 16.9 | 6.462 | 9.232 | 5.588 | 25.2% | 2.8% to 36.8% | 22.9% |
| 100 | 1023 | 17.5 | 4.44 | 9.242 | 4.1 | 14.7% | -1.1% to 24.0% | 13.3% |
| 200 | 880 | 18.7 | 3.489 | 9.243 | 3.311 | 9.9% | 0.4% to 17.1% | 8.2% |

| clicks seen | rule | paused | paused but good | test conversions in paused-but-good | test CVR of paused | test CVR all |
|---|---|---|---|---|---|---|
| 20 | zero_conv_rule | 455 | 75 (16.5%) | 18,018 | 3.49% | 7.31% |
| 20 | bayes_rule | 1 | 1 (100.0%) | 388 | 2.96% | 7.31% |
| 30 | zero_conv_rule | 354 | 45 (12.7%) | 9,502 | 2.57% | 7.31% |
| 30 | bayes_rule | 1 | 1 (100.0%) | 388 | 2.96% | 7.31% |
| 50 | zero_conv_rule | 233 | 20 (8.6%) | 4,819 | 2.47% | 7.32% |
| 50 | bayes_rule | 7 | 0 (0.0%) | 0 | 6.42% | 7.32% |

## panel_cat1.parquet  (2800 segments, 638 campaigns, 2,922,771 test clicks, test CVR 7.38%)

| clicks seen | segments | prior strength | RMSE raw (pp) | RMSE campaign only (pp) | RMSE shrunk (pp) | MSE cut vs raw | 95% CI | MSE cut, equal weight |
|---|---|---|---|---|---|---|---|---|
| 10 | 2795 | 7.2 | 9.339 | 9.72 | 6.68 | 48.8% | 38.7% to 56.8% | 48.0% |
| 20 | 2790 | 9.0 | 7.426 | 9.722 | 6.12 | 32.1% | 18.8% to 42.6% | 32.6% |
| 30 | 2778 | 9.3 | 6.455 | 9.724 | 5.477 | 28.0% | 20.3% to 35.3% | 26.1% |
| 50 | 2739 | 11.0 | 4.989 | 9.727 | 4.489 | 19.0% | 11.1% to 26.5% | 17.2% |
| 100 | 2512 | 12.2 | 4.002 | 9.735 | 3.804 | 9.6% | 3.6% to 15.3% | 10.8% |
| 200 | 1915 | 13.5 | 3.344 | 9.756 | 3.278 | 3.9% | -0.9% to 8.0% | 5.6% |

| clicks seen | rule | paused | paused but good | test conversions in paused-but-good | test CVR of paused | test CVR all |
|---|---|---|---|---|---|---|
| 20 | zero_conv_rule | 1408 | 254 (18.0%) | 10,839 | 2.52% | 7.39% |
| 20 | bayes_rule | 7 | 6 (85.7%) | 197 | 1.03% | 7.39% |
| 30 | zero_conv_rule | 1183 | 183 (15.5%) | 6,622 | 2.18% | 7.39% |
| 30 | bayes_rule | 47 | 11 (23.4%) | 212 | 2.89% | 7.39% |
| 50 | zero_conv_rule | 844 | 106 (12.6%) | 2,562 | 1.88% | 7.4% |
| 50 | bayes_rule | 356 | 29 (8.1%) | 793 | 2.63% | 7.4% |

## panel_cat3.parquet  (1293 segments, 656 campaigns, 2,982,768 test clicks, test CVR 7.33%)

| clicks seen | segments | prior strength | RMSE raw (pp) | RMSE campaign only (pp) | RMSE shrunk (pp) | MSE cut vs raw | 95% CI | MSE cut, equal weight |
|---|---|---|---|---|---|---|---|---|
| 10 | 1290 | 8.1 | 9.794 | 9.059 | 6.999 | 48.9% | 37.0% to 59.4% | 54.0% |
| 20 | 1286 | 10.2 | 7.428 | 9.061 | 6.137 | 31.7% | 15.5% to 44.3% | 37.1% |
| 30 | 1283 | 11.5 | 6.537 | 9.062 | 5.717 | 23.5% | 8.8% to 35.6% | 27.8% |
| 50 | 1278 | 12.0 | 5.702 | 9.063 | 5.196 | 17.0% | 5.1% to 26.5% | 20.0% |
| 100 | 1230 | 12.9 | 4.075 | 9.067 | 3.955 | 5.8% | -3.1% to 13.6% | 11.0% |
| 200 | 1084 | 13.8 | 3.589 | 9.062 | 3.537 | 2.9% | -4.5% to 7.9% | 5.1% |

| clicks seen | rule | paused | paused but good | test conversions in paused-but-good | test CVR of paused | test CVR all |
|---|---|---|---|---|---|---|
| 20 | zero_conv_rule | 558 | 113 (20.3%) | 16,159 | 3.04% | 7.34% |
| 20 | bayes_rule | 6 | 6 (100.0%) | 740 | 1.94% | 7.34% |
| 30 | zero_conv_rule | 428 | 62 (14.5%) | 5,842 | 2.33% | 7.34% |
| 30 | bayes_rule | 9 | 5 (55.6%) | 687 | 2.09% | 7.34% |
| 50 | zero_conv_rule | 297 | 33 (11.1%) | 3,381 | 2.31% | 7.34% |
| 50 | bayes_rule | 162 | 9 (5.6%) | 528 | 2.52% | 7.34% |
