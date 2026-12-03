import json
import urllib.request
from pathlib import Path

import fsspec
import polars as pl

from src.utils import DATA_DIR

INDEX_URL = "https://raw.githubusercontent.com/jump-cellpainting/datasets/v0.11.0/manifests/profile_index.json"
SUBSET = "compound"
KEYS = ["Metadata_Source", "Metadata_Plate", "Metadata_Well"]


def download_profile_file(subset=SUBSET):
    index = json.load(urllib.request.urlopen(INDEX_URL))
    url = next(d["url"] for d in index if d["subset"] == subset)
    key = url.split(".amazonaws.com/")[1].replace("cpg0016-jump-assembled/", "cpg0016-jump/")
    local = DATA_DIR / "profiles" / "raw" / Path(key).name
    if not local.exists():
        local.parent.mkdir(parents=True, exist_ok=True)
        fsspec.filesystem("s3", anon=True).get(f"cellpainting-gallery/{key}", str(local))
    return local


wells = pl.read_csv(DATA_DIR / "selected_wells.csv").select(KEYS + ["compound"])
plates = wells["Metadata_Plate"].unique().to_list()

profiles = (pl.scan_parquet(download_profile_file())
              .filter(pl.col("Metadata_Plate").is_in(plates))
              .join(wells.lazy(), on=KEYS)
              .collect())

out = DATA_DIR / "profiles" / f"profiles_{SUBSET}.parquet"
profiles.write_parquet(out)
print("wells requested:", wells.height, "| profiles found:", profiles.height)
print(profiles.group_by("compound").agg(pl.col("Metadata_JCP2022").unique()).sort("compound"))