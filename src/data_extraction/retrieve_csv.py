import urllib.request
from pathlib import Path

import polars as pl

DATA = next(p for p in Path(__file__).resolve().parents if (p / "pyproject.toml").exists()) / "data"
BATCHES = ["20210723_Run2", "20210803_Run5"]
DMSO = "JCP2022_033924"
COMPOUNDS = {
    "aspirin": "JCP2022_008461", "ibuprofen": "JCP2022_029646",
    "butylparaben": "JCP2022_073093", "ampicillin": "JCP2022_004119",
    "tobramycin": "JCP2022_059846", "nicotine": "JCP2022_084364",
    "biotin": "JCP2022_107379", "melatonin": "JCP2022_017740",
    "nocodazole": "JCP2022_047835", "colchicine": "JCP2022_033814",
    "7-ethylcamptothecin": "JCP2022_057405", "cycloheximide": "JCP2022_109917",
    "vorinostat": "JCP2022_097466", "cortisol": "JCP2022_042931",
    "curcumin": "JCP2022_093608", "retinoic_acid": "JCP2022_083214",
    "rotenone": "JCP2022_042266", "rapamycin": "JCP2022_018522",
    "resveratrol": "JCP2022_051785", "quercetin": "JCP2022_077797",
}
KEYS = ["Metadata_Source", "Metadata_Plate", "Metadata_Well"]

(DATA / "metadata").mkdir(parents=True, exist_ok=True)
for f in ["well.csv.gz", "plate.csv.gz"]:
    if not (DATA / "metadata" / f).exists():
        urllib.request.urlretrieve("https://github.com/jump-cellpainting/datasets/raw/main/metadata/" + f, DATA / "metadata" / f)

well = pl.read_csv(DATA / "metadata" / "well.csv.gz")
plate = pl.read_csv(DATA / "metadata" / "plate.csv.gz")
profiles = pl.read_parquet(DATA / "profiles/raw/profiles_var_mad_int_featselect_harmony.parquet", columns=KEYS).unique()

w = (well.filter(pl.col("Metadata_Source") == "source_7")
         .join(plate, on=["Metadata_Source", "Metadata_Plate"])
         .filter(pl.col("Metadata_Batch").is_in(BATCHES))
         .join(profiles, on=KEYS, how="semi"))

names = pl.DataFrame({"Metadata_JCP2022": list(COMPOUNDS.values()), "compound": list(COMPOUNDS)})
comp = w.join(names, on="Metadata_JCP2022")

plates = comp["Metadata_Plate"].unique().to_list()
dmso = w.filter((pl.col("Metadata_JCP2022") == DMSO) & pl.col("Metadata_Plate").is_in(plates)).with_columns(pl.lit("dmso").alias("compound"))
dmso = pl.concat([dmso.filter(pl.col("Metadata_Plate") == p).sample(n=6, seed=0) for p in plates])

pl.concat([comp, dmso]).sort("compound", "Metadata_Plate", "Metadata_Well").write_csv(DATA / "selected_wells.csv")
print(comp.group_by("compound").agg(pl.col("Metadata_Well").count().alias("wells")).sort("wells"))
print("compound wells:", comp.height, "| DMSO wells:", dmso.height)