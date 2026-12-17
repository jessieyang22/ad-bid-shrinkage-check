"""Download the Criteo Attribution Modeling for Bidding dataset (623 MB, CC BY-NC-SA 4.0)
from its public Hugging Face mirror and cache a parquet copy of the columns we use."""
import subprocess
from pathlib import Path
import pandas as pd

URL = "https://huggingface.co/datasets/criteo/criteo-attribution-dataset/resolve/main/criteo_attribution_dataset.tsv.gz"
RAW = Path(__file__).resolve().parent.parent / "data" / "raw"
COLS = ["timestamp", "campaign", "attribution", "click", "cat1", "cat2", "cat3"]

if __name__ == "__main__":
    RAW.mkdir(parents=True, exist_ok=True)
    gz = RAW / "criteo_attribution_dataset.tsv.gz"
    if not gz.exists():
        subprocess.run(["curl", "-sSL", "--fail", "-o", str(gz), URL], check=True)
    pd.read_csv(gz, sep="\t", usecols=COLS).to_parquet(RAW / "criteo.parquet")
    print("ok", gz.stat().st_size, "bytes")
