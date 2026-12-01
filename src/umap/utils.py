import numpy as np
from scipy.stats import gaussian_kde
import plotly.graph_objects as go
import polars as pl

def average_among_well(df):
    # 3 sites -> one embedding
    keys = ['source', 'batch', 'compound', 'plate', 'well']
    cols = [f"e{i}" for i in range(len(df['embedding'][0]))]
    return (
        # divide embedding on single elements -> mean -> construct embedding back
        df.with_columns(pl.col('embedding').list.to_struct(fields=cols))
        .unnest('embedding')
        .group_by(keys, maintain_order=True)
        .agg(pl.col(cols).mean())
        .select(*keys, pl.concat_list(cols).alias('embedding'))
    )

def normalize_by_dmso(df):
    # DMSO -- common starting point
    cols = [f"e{i}" for i in range(len(df['embedding'][0]))]
    dmso_mean = lambda c: pl.col(c).filter(pl.col('compound') == 'dmso').mean().over('plate')
    return (
        df.with_columns(pl.col('embedding').list.to_struct(fields=cols))
        .unnest('embedding')
        .with_columns([pl.col(c) - dmso_mean(c) for c in cols])
        .with_columns(pl.concat_list(cols).alias('embedding'))
        .drop(cols)
    )

def kde_dmso(emb_umap, compounds, fig):
    is_dmso = compounds == 'dmso'
    x, y = emb_umap[is_dmso, 0], emb_umap[is_dmso, 1]
    kde = gaussian_kde(np.vstack([x, y]))

    n = 3
    xi = np.linspace(x.min()-n, x.max()+n, 200)
    yi = np.linspace(y.min()-n, y.max()+n, 200)
    X, Y = np.meshgrid(xi, yi)
    Z = kde(np.vstack([X.ravel(), Y.ravel()])).reshape(X.shape)

    fig.add_trace(go.Contour(
        x=xi, y=yi, z=Z,
        colorscale="Blues", ncontours=20,
        contours=dict(coloring="heatmap"),
        opacity=0.5, showscale=False, 
        name="dmso", hoverinfo='skip',
        )
    )
    return fig

def load_profiles(profiles_path, wells_path):
    # keep only selected wells, features -> one 'embedding' list (same format as image embeddings)
    keys = ['Metadata_Source', 'Metadata_Plate', 'Metadata_Well']
    wells = pl.read_csv(wells_path).select(keys)
    profiles = pl.read_parquet(profiles_path).join(wells, on=keys, how='semi')
    feats = [c for c, t in profiles.schema.items() if t.is_float()]
    return profiles.select(
        pl.col('compound'),
        pl.col('Metadata_Plate').alias('plate'),
        pl.col('Metadata_Well').alias('well'),
        pl.concat_list(feats).alias('embedding'),
    )

def dmso_distance(df):
    # mean distance to the plate's DMSO centre, per compound
    X = np.array(df['embedding'].to_list())
    plates = df['plate'].to_numpy()
    compounds = df['compound'].to_numpy()
    dist = np.zeros(len(X))
    for p in np.unique(plates):
        on_plate = plates == p
        centre = X[on_plate & (compounds == 'dmso')].mean(axis=0)
        dist[on_plate] = np.linalg.norm(X[on_plate] - centre, axis=1)
    for c in sorted(set(compounds), key=lambda c: dist[compounds == c].mean()):
        print(f"{c}: {dist[compounds == c].mean():.3f}")

def load_clustered(path):
    # X_* features -> matrix, plus compound and cluster labels
    df = pl.read_parquet(path)
    feats = [c for c in df.columns if c.startswith('X_')]
    return df.select(feats).to_numpy(), df['compound'].to_numpy(), df['cluster'].to_numpy()
