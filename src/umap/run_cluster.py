import umap
import plotly.express as px
import numpy as np
import polars as pl
from sklearn.cluster import HDBSCAN
from src.umap.utils import load_profiles, normalize_by_dmso

def build_umap(cluster_dmso=True):
    df = load_profiles("data/profiles/profiles_compound.parquet", "data/selected_wells.csv")
    df = normalize_by_dmso(df)
    if not cluster_dmso:
        df = df.filter(pl.col('compound') != 'dmso')
    emb = np.array(df["embedding"].to_list())

    # umap to 10 dims -> hdbscan for cluster labels
    emb_8 = umap.UMAP(
        n_components=8,
        metric='euclidean',
        n_neighbors=10,
        min_dist=0.0,
        random_state=1
    ).fit_transform(emb)
    labels = HDBSCAN(
        min_cluster_size=3,
        min_samples=4,
        cluster_selection_method='leaf'
    ).fit_predict(emb_8)

    df = df.with_columns(pl.Series("cluster", labels))
    print(df.group_by("cluster").agg(pl.col("compound").count().alias("wells"), pl.col("compound").unique().alias("compounds")).sort("cluster"))

    # basic umap to 2 dims just for visualisation
    emb_2 = umap.UMAP(n_components=2, metric='cosine', random_state=1).fit_transform(emb)

    compounds = df['compound'].to_numpy()
    clusters = labels.astype(str)

    # points are coloured by cluster (-1 is noise)
    fig = px.scatter(
        x=emb_2[:, 0], y=emb_2[:, 1], color=clusters, hover_name=compounds,
        title='Klastrowanie CellProfiler',
        color_discrete_sequence=px.colors.qualitative.Alphabet,
    )
    fig.show()

    fig.write_html("docs/cluster.html", include_plotlyjs="cdn")

build_umap(cluster_dmso=False)
