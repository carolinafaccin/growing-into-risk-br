"""The cases step: tables and maps of every case, in outputs_dir/growing-into-risk-br."""
import geopandas as gpd
import pandas as pd

from src.cases.crossing import flood_crossing, municipality, municipality_table, state_flood, state_table
from src.cases.definitions import CASES
from src.data.context import read_water
from src.figures import case_maps


def run(sgb_dir, sources_dir, pop_dir, out, slugs=None):
    """Tables and maps of every case (or of `slugs`). Returns {slug: results} for the report."""
    municipalities = pd.read_csv(sgb_dir / "municipios.csv", dtype=str, encoding="utf-8")
    boundaries = gpd.read_parquet(sgb_dir / "malha_municipal_ibge_2024.parquet")[["cd_mun", "geometry"]].to_crs(4674)
    w = pd.read_csv(out / "tables" / "population_high_susceptibility.csv", dtype={"cd_mun": str}, encoding="utf-8")
    tables = out / "tables" / "cases"
    tables.mkdir(parents=True, exist_ok=True)
    results = {}
    for slug in slugs or CASES:
        case = CASES[slug]
        hexes, p22, crs, classes, flood = municipality(case, sgb_dir, sources_dir, pop_dir, boundaries)
        r = {"case": case, "municipality": municipality_table(case, w)}
        r["state"], r["top"] = state_table(case, w)
        r["hex_grew"] = int(((hexes.pop_2022 - hexes.pop_2010) > 20).sum())
        r["hex_high_grew"] = int(((hexes.high_2022 - hexes.high_2010) > 20).sum())
        if case.flood:
            pts, mun = state_flood(case, sgb_dir, sources_dir, pop_dir, boundaries, municipalities)
            r["flood"] = pd.concat([flood_crossing(p22, case.city), flood_crossing(pts, f"{len(mun)} mapped municipalities of {case.uf} reached by the flood")],
                                   ignore_index=True)
            r["flood"].round(2).to_csv(tables / f"{slug}_flood_2024.csv", index=False, encoding="utf-8")
        r["municipality"].round(2).to_csv(tables / f"{slug}_municipality.csv", index=False, encoding="utf-8")
        r["state"].round(2).to_csv(tables / f"{slug}_state.csv", index=False, encoding="utf-8")
        r["top"].round(2).to_csv(tables / f"{slug}_state_top5.csv", index=False, encoding="utf-8")
        hexes.drop(columns=["q", "r"]).to_parquet(tables / f"{slug}_hexagons.parquet")
        boundary = boundaries[boundaries.cd_mun == case.cd_mun]
        xmin, ymin, xmax, ymax = boundary.total_bounds
        water = read_water(sources_dir, (xmin - 0.05, ymin - 0.05, xmax + 0.05, ymax + 0.05))
        case_maps.draw(case, hexes, boundary, classes, flood, water, out / "figures" / f"case_{slug}.png")
        results[slug] = r
        print(f"{slug}: ok")
    return results
