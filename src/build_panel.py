"""Turn the Criteo attribution file into a per-unit click panel.

Unit = campaign x cat2 (a keyword-sized slice: median about 120 clicks over 31 days).
Train = days 0-14, test = days 15-30. Conversion = attribution == 1 on a clicked
impression (a post-click conversion credited to this channel).

For every unit we keep, for each budget n in BUDGETS, the conversions in its
first n train clicks, so we can ask how good a CVR estimate is after n clicks.
"""
import sys
from pathlib import Path
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
RAW = ROOT / "data" / "raw"
OUT = ROOT / "data" / "panel.parquet"
SPLIT_DAY = 15
BUDGETS = [10, 20, 30, 50, 100, 200]
UNIT_COL = "cat2"


def load_clicks():
    pq = RAW / "criteo.parquet"
    cols = ["timestamp", "campaign", "attribution", "click", "cat1", "cat2", "cat3"]
    if pq.exists():
        df = pd.read_parquet(pq, columns=cols)
    else:
        df = pd.read_csv(RAW / "criteo_attribution_dataset.tsv.gz", sep="\t", usecols=cols)
    c = df[df.click == 1].copy()
    c["day"] = (c.timestamp // 86400).astype(int)
    return c


def build(c, unit_col=UNIT_COL):
    c = c.sort_values("timestamp")
    tr = c[c.day < SPLIT_DAY].copy()
    te = c[c.day >= SPLIT_DAY]
    key = ["campaign", unit_col]
    tr["k"] = tr.groupby(key).cumcount() + 1
    tr["cum"] = tr.groupby(key).attribution.cumsum()
    g = tr.groupby(key).agg(train_clicks=("click", "size"), train_conv=("attribution", "sum"))
    for n in BUDGETS:
        g[f"conv_at_{n}"] = tr[tr.k == n].set_index(key)["cum"]
    t = te.groupby(key).agg(test_clicks=("click", "size"), test_conv=("attribution", "sum"))
    panel = g.join(t, how="inner").reset_index().rename(columns={unit_col: "segment"})
    camp = tr.groupby("campaign").agg(camp_train_clicks=("click", "size"),
                                      camp_train_conv=("attribution", "sum")).reset_index()
    panel = panel.merge(camp, on="campaign")
    panel["unit_col"] = unit_col
    return panel


if __name__ == "__main__":
    c = load_clicks()
    cols = sys.argv[1:] or ["cat2", "cat1", "cat3"]
    for col in cols:
        p = build(c, col)
        out = OUT if col == UNIT_COL else ROOT / "data" / f"panel_{col}.parquet"
        p.to_parquet(out)
        print(col, len(p), "units ->", out.name)
