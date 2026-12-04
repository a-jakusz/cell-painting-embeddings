import umap
import numpy as np
import plotly.express as px
from src.umap.utils import kde_dmso, load_profiles, normalize_by_dmso, dmso_distance

def build_umap():
    reducer = umap.UMAP(metric='euclidean', random_state=1)

    df = load_profiles("data/profiles/profiles_compound.parquet", "data/selected_wells.csv")
    dmso_distance(df)
    df = normalize_by_dmso(df)

    emb = np.array(df["embedding"].to_list())

    emb_umap = reducer.fit_transform(emb)

    compounds = df['compound'].to_numpy()

    is_dmso = compounds == 'dmso'
    fig = px.scatter(
        x=emb_umap[~is_dmso, 0], y=emb_umap[~is_dmso, 1],
        title='Reprezentacja CellProfiler',
        color=compounds[~is_dmso],
        color_discrete_sequence=px.colors.qualitative.Alphabet
    )

    # kde
    fig = kde_dmso(emb_umap, compounds, fig)

    fig.show()
    fig.write_html("docs/profile.html", include_plotlyjs="cdn")

build_umap()
