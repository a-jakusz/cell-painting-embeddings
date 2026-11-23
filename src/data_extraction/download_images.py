import polars as pl

from src.utils import DATA_DIR, save_site_image

SITES = [1, 2, 3]

wells = pl.read_csv(DATA_DIR / "selected_wells.csv")

for row in wells.iter_rows(named=True):
    for site in SITES:
        save_site_image(row["Metadata_Source"], row["Metadata_Batch"], row["Metadata_Plate"],
                        row["Metadata_Well"], site, group=row["compound"])
    print(row["compound"], row["Metadata_Plate"], row["Metadata_Well"])