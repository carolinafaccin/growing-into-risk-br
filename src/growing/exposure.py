"""Population in high-susceptibility areas, by municipality, process and census year.

For each state: the population points (census population placed on the census addresses of 2010 and 2022) that fall
inside the municipalities with an SGB map are summed (1) inside the municipal boundary and (2) inside the
high-susceptibility polygons of each process. A point inside two overlapping high polygons of
the same process counts once.
"""
import geopandas as gpd
import numpy as np
import pandas as pd
import pyarrow.dataset as ds
import shapely

from .config import HIGH, PROCESSES, THEME, UF_CODES, YEARS


def read_points(pop_dir, year, uf, bbox):
    """Population points of a state inside bbox (lon/lat, SIRGAS 2000): lon, lat, w_pes."""
    xmin, ymin, xmax, ymax = bbox
    f = ds.field
    t = ds.dataset(pop_dir / str(year) / f"pontos_uf={UF_CODES[uf]}.parquet").to_table(
        columns=["lon", "lat", "w_pes"],
        filter=(f("lon") >= xmin) & (f("lon") <= xmax) & (f("lat") >= ymin) & (f("lat") <= ymax))
    return t.to_pandas()


def read_high(sgb_dir, uf, process):
    """High-susceptibility polygons of a process in a state (empty if the state has no such map)."""
    f = sgb_dir / f"suscetibilidade_{THEME[process]}_{uf}.parquet"
    if not f.exists():
        return gpd.GeoDataFrame(columns=["cd_mun", "geometry"], geometry="geometry", crs=4674)
    g = gpd.read_parquet(f, columns=["cd_mun", "processo", "classe_num", "geometry"],
                         filters=[("processo", "==", process), ("classe_num", ">=", HIGH)])
    return g[["cd_mun", "geometry"]].reset_index(drop=True)


def sum_inside(points, polygons, key):
    """Sum of points.w_pes inside each polygon group `key`, counting a point once per group."""
    if len(polygons) == 0 or len(points) == 0:
        return pd.Series(dtype=float)
    tree = shapely.STRtree(polygons.geometry.values)
    geoms = shapely.points(points.lon.to_numpy(), points.lat.to_numpy())
    ip, ig = tree.query(geoms, predicate="within")
    pairs = pd.DataFrame({"p": ip, "k": polygons[key].to_numpy()[ig]}).drop_duplicates()
    return pd.Series(points.w_pes.to_numpy()[pairs.p], index=pairs.k).groupby(level=0).sum()


def state(sgb_dir, pop_dir, uf, municipalities, boundaries):
    """Long table for one state: cd_mun, year, process ('total' = whole municipality), population.

    Municipality by municipality: the points inside its bounding box, then inside its boundary, then inside the
    high-susceptibility polygons of that municipality's map."""
    mun = boundaries[boundaries.cd_mun.isin(municipalities.cd_mun[municipalities.sigla_uf == uf])]
    if mun.empty:
        return pd.DataFrame()
    high = {p: read_high(sgb_dir, uf, p) for p in PROCESSES}
    rows = []
    for year in YEARS:
        pts = read_points(pop_dir, year, uf, tuple(mun.total_bounds))
        lon, lat = pts.lon.to_numpy(), pts.lat.to_numpy()
        for cd, geom in zip(mun.cd_mun, mun.geometry):
            xmin, ymin, xmax, ymax = geom.bounds
            box = (lon >= xmin) & (lon <= xmax) & (lat >= ymin) & (lat <= ymax)
            shapely.prepare(geom)
            sub = pts[box][shapely.contains_xy(geom, lon[box], lat[box])]
            rows.append({"cd_mun": cd, "year": year, "process": "total", "population": sub.w_pes.sum()})
            for p, g in high.items():
                s = sum_inside(sub, g[g.cd_mun == cd], "cd_mun")
                if len(s):
                    rows.append({"cd_mun": cd, "year": year, "process": p, "population": s.iloc[0]})
    return pd.DataFrame(rows)


def wide(long, municipalities):
    """One row per municipality and process, with 2010 and 2022 population inside high susceptibility and in
    the whole municipality, the change in each and the change outside high susceptibility."""
    t = long.pivot_table(index=["cd_mun", "process"], columns="year", values="population", aggfunc="sum")
    t.columns = [f"pop_{c}" for c in t.columns]
    t = t.reset_index()
    tot = t[t.process == "total"].drop(columns="process").set_index("cd_mun").add_prefix("mun_")
    # every municipality mapped for the process; one with no point inside its high-susceptibility areas gets zero
    mapped = pd.concat(pd.DataFrame({"cd_mun": municipalities.loc[municipalities[f"{p}_esquema"] == "ordinal", "cd_mun"],
                                     "process": p}) for p in PROCESSES)
    hz = mapped.merge(t[t.process != "total"], on=["cd_mun", "process"], how="left").join(tot, on="cd_mun")
    for c in ("pop_2010", "pop_2022"):
        hz[c] = hz[c].fillna(0.0)
    hz = hz.merge(municipalities[["cd_mun", "nm_mun", "sigla_uf"]], on="cd_mun")
    hz["change"] = hz.pop_2022 - hz.pop_2010
    hz["change_pct"] = np.where(hz.pop_2010 > 0, hz.change / hz.pop_2010 * 100, np.nan)
    out10, out22 = hz.mun_pop_2010 - hz.pop_2010, hz.mun_pop_2022 - hz.pop_2022
    hz["change_outside"] = out22 - out10
    hz["change_outside_pct"] = np.where(out10 > 0, (out22 - out10) / out10 * 100, np.nan)
    hz["share_2010"] = hz.pop_2010 / hz.mun_pop_2010 * 100
    hz["share_2022"] = hz.pop_2022 / hz.mun_pop_2022 * 100
    hz["process"] = hz.process.map(PROCESSES)
    cols = ["cd_mun", "nm_mun", "sigla_uf", "process", "pop_2010", "pop_2022", "change", "change_pct",
            "mun_pop_2010", "mun_pop_2022", "change_outside", "change_outside_pct", "share_2010", "share_2022"]
    return hz[cols].sort_values(["process", "cd_mun"]).reset_index(drop=True)
