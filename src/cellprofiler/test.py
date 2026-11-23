
# import json
# import urllib.request
# from pathlib import Path
 
# import fsspec
# import polars as pl
 
# INDEX_URL = (
#     "https://raw.githubusercontent.com/jump-cellpainting/datasets/"
#     "v0.11.0/manifests/profile_index.json"
# )
# DATA_DIR = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists()) / "data"
# PROFILES_DIR = DATA_DIR / "profiles"
# KEYS = ["Metadata_Source", "Metadata_Plate", "Metadata_Well"]
 
# # "compound" (batch-corrected, features X_1...) or "compound_interpretable" (named features)
# SUBSET = "compound"
 
 
# def profile_url(subset=SUBSET):
#     with urllib.request.urlopen(INDEX_URL) as r:
#         index = json.load(r)
#     url = next(d["url"] for d in index if d["subset"] == subset)
#     return url.replace("/cpg0016-jump-assembled/", "/cpg0016-jump/")
 
 
# def _select(lf, wells):
#     # keep only our wells; the join adds the "compound" column
#     return (
#         lf.filter(
#             pl.col("Metadata_Source").is_in(wells["Metadata_Source"].unique().to_list())
#             & pl.col("Metadata_Plate").is_in(wells["Metadata_Plate"].unique().to_list())
#         )
#         .join(wells.lazy(), on=KEYS, how="inner")
#         .collect()
#     )
 
 
# def download_profile_file(url):
#     key = url.split(".amazonaws.com/")[1]
#     local = PROFILES_DIR / "raw" / Path(key).name
#     if not local.exists():
#         local.parent.mkdir(parents=True, exist_ok=True)
#         fsspec.filesystem("s3", anon=True).get(f"cellpainting-gallery/{key}", str(local))
#     return local
 
 
# def fetch_profiles(wells, subset=SUBSET):
#     url = profile_url(subset)
#     try:
#         # way 1 (notebook): lazy read over https
#         return _select(pl.scan_parquet(url), wells)
#     except Exception as e:
#         print("Lazy https read failed:", repr(e), "- downloading the whole file")
#         return _select(pl.scan_parquet(download_profile_file(url)), wells)
 
 
# def feature_columns(df):
#     return [c for c in df.columns if not c.startswith("Metadata") and c != "compound"]
 
 
# def main():
#     emb = pl.read_parquet(DATA_DIR / "embeddings" / "embs.parquet")
#     wells = emb.select(
#         pl.col("source").alias("Metadata_Source"),
#         pl.col("plate").alias("Metadata_Plate"),
#         pl.col("well").alias("Metadata_Well"),
#         "compound",
#     ).unique()
 
#     df = fetch_profiles(wells)
 
#     # checks
#     print(f"wells requested: {wells.height}, found: {df.height}")
#     missing = wells.join(df.select(KEYS), on=KEYS, how="anti")
#     if missing.height:
#         print("Missing:")
#         print(missing.sort(KEYS))
#     print("Duplicate keys:", df.select(KEYS).is_duplicated().sum())
#     print(df.group_by("compound").agg(pl.col("Metadata_JCP2022").unique().alias("jcp")).sort("compound"))
 
#     # are profiles already centered on DMSO? (mean_abs should be << typical std)
#     feats = feature_columns(df)
#     typical_std = df.select(pl.mean_horizontal(pl.col(feats).std())).item()
#     dm = (df.filter(pl.col("compound") == "dmso")
#             .group_by("Metadata_Plate").agg(pl.col(feats).mean())
#             .with_columns(pl.mean_horizontal([pl.col(c).abs() for c in feats]).alias("mean_abs"))
#             .select("Metadata_Plate", "mean_abs").sort("Metadata_Plate"))
#     print(f"features: {len(feats)}, typical feature std: {typical_std:.3f}")
#     print(dm)
 
#     PROFILES_DIR.mkdir(parents=True, exist_ok=True)
#     out = PROFILES_DIR / f"profiles_{SUBSET}.parquet"
#     df.write_parquet(out)
#     print("saved:", out)
 
 
# if __name__ == "__main__":
#     main()

import polars as pl
from jump_portrait.fetch import get_item_location_metadata

prof = pl.read_parquet(
    "data/profiles/raw/profiles_var_mad_int_featselect_harmony.parquet",
    columns=["Metadata_Source", "Metadata_Plate", "Metadata_Well", "Metadata_JCP2022"],
)
JCP = "JCP2022_008461"   # аспирин

print(prof.filter((pl.col("Metadata_Source") == "source_7") & (pl.col("Metadata_JCP2022") == JCP))
          .sort("Metadata_Plate", "Metadata_Well"))          # где аспирин по профилям

idx = get_item_location_metadata(JCP, input_column="JCP2022")
print(idx.filter(pl.col("Metadata_Source") == "source_7")
         .select("Metadata_Batch", "Metadata_Plate", "Metadata_Well")
         .sort("Metadata_Plate", "Metadata_Well"))           # где аспирин по индексу

import urllib.request, polars as pl
url = "https://github.com/jump-cellpainting/datasets/raw/main/metadata/well.csv.gz"
urllib.request.urlretrieve(url, "data/well.csv.gz")
w = pl.read_csv("data/well.csv.gz")
print(w.columns)
print(w.filter((pl.col("Metadata_Source") == "source_7") & (pl.col("Metadata_Plate") == "CP2-SC1-04")
               & pl.col("Metadata_Well").is_in(["A02", "A23", "B02", "H22"])))

