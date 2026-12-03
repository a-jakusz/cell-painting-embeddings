import polars as pl
from sklearn.cluster import HDBSCAN
from sklearn.decomposition import PCA

from src.utils import DATA_DIR

PCA_COMPONENTS = 50  # 50, 100 or None

df = pl.read_parquet(DATA_DIR / "profiles" / "profiles_compound.parquet")
feats = [c for c, t in df.schema.items() if t in (pl.Float32, pl.Float64)]
X = df.select(feats).to_numpy()

if PCA_COMPONENTS:
    X = PCA(n_components=PCA_COMPONENTS).fit_transform(X)

labels = HDBSCAN(
    # min_samples=3,
    min_cluster_size=3
).fit_predict(X)

df = df.with_columns(pl.Series("cluster", labels))
df.write_parquet(DATA_DIR / "profiles" / "compounds_clustered.parquet")
print(df.group_by("cluster").agg(pl.col("compound").count().alias("wells"), pl.col("compound").unique().alias("compounds")).sort("cluster"))

