"""Case studies: a state and one of its municipalities, looked at inside the city.

For the municipality, the population points of 2010 and 2022 are binned into hexagons (in metres, in the UTM zone
of the city), keeping apart the people inside the high-susceptibility polygons of the case's process. For a case
with an observed flood extent, the 2022 points are also crossed with the extent and with every susceptibility
class of the flood map, in the municipality and in every mapped municipality of the state the extent touches.
"""
from dataclasses import dataclass

import geopandas as gpd
import numpy as np
import pandas as pd
import pyogrio
import shapely

from .config import PROCESSES, THEME, YEARS
from .exposure import read_points

# Possantti et al. (2024), database of the May 2024 flood in the Guaíba hydrographic region (v1.4, January 2025)
FLOOD_2024 = "possantti/cheias_rhguaiba_2024/v1.4/t0/cheias_rhguaiba_2024_db_v14.gpkg"
FLOOD_2024_LAYER = "rhguaiba_planet-skysat_inundacao_obs_20240506"   # Planet and SkySat, 6 May 2024, whole region
CLASSES = {4: "high", 3: "medium", 2: "low", 0: "not classed"}        # classe_num of the SGB maps; 0: outside


@dataclass
class Case:
    slug: str
    uf: str
    state: str
    cd_mun: str
    city: str
    process: str              # inundacao or movimento_massa
    hex_m: float = 400        # hexagon circumradius, metres
    zoom: str = "municipality"  # "municipality" or "urban": the map frames the populated part of the municipality
    flood: bool = False       # cross with the observed May 2024 flood extent
    title: str = ""


CASES = {c.slug: c for c in [
    Case("sc_itajai", "SC", "Santa Catarina", "4208203", "Itajaí", "inundacao", hex_m=350,
         title="Itajaí: a city growing on its floodplain"),
    Case("rs_porto_alegre", "RS", "Rio Grande do Sul", "4314902", "Porto Alegre", "inundacao", hex_m=400,
         flood=True, title="Porto Alegre: the flood map and the May 2024 flood"),
    Case("rj_petropolis", "RJ", "Rio de Janeiro", "3303906", "Petrópolis", "movimento_massa", hex_m=300,
         zoom="urban", title="Petrópolis: holding on to the slopes"),
    Case("am_manaus", "AM", "Amazonas", "1302603", "Manaus", "movimento_massa", hex_m=400, zoom="urban",
         title="Manaus: new neighborhoods on landslide-prone ground"),
]}


# --- hexagons (pointy top), in projected metres -------------------------------------------------------------
def hex_index(x, y, size):
    """Axial coordinates (q, r) of the hexagon of circumradius `size` that contains each point."""
    q = (np.sqrt(3) / 3 * x - y / 3) / size
    r = (2 / 3 * y) / size
    s = -q - r
    rq, rr, rs = np.round(q), np.round(r), np.round(s)
    dq, dr, ds = np.abs(rq - q), np.abs(rr - r), np.abs(rs - s)
    fix_q = (dq > dr) & (dq > ds)
    fix_r = ~fix_q & (dr > ds)
    rq = np.where(fix_q, -rr - rs, rq)
    rr = np.where(fix_r, -rq - rs, rr)
    return rq.astype(np.int64), rr.astype(np.int64)


def hex_polygons(q, r, size):
    cx = size * (np.sqrt(3) * q + np.sqrt(3) / 2 * r)
    cy = size * 1.5 * r
    ang = np.deg2rad(30 + 60 * np.arange(6))
    return [shapely.Polygon(np.c_[x + size * np.cos(ang), y + size * np.sin(ang)]) for x, y in zip(cx, cy)]


# --- inputs ---------------------------------------------------------------------------------------------------
def read_classes(sgb_dir, uf, process, cd_mun=None):
    """Every classed polygon (classe_num 2-4) of a process in a state, or in one municipality."""
    filters = [("processo", "==", process), ("esquema", "==", "ordinal")]
    if cd_mun is not None:
        filters.append(("cd_mun", "==", cd_mun))
    g = gpd.read_parquet(sgb_dir / f"suscetibilidade_{THEME[process]}_{uf}.parquet",
                         columns=["cd_mun", "classe_num", "geometry"], filters=filters)
    return g.reset_index(drop=True)


def read_flood(sources_dir, bounds=None):
    """The observed flood extent of 6 May 2024 (SIRGAS 2000 lon/lat, 2D), optionally cut to a lon/lat box."""
    g = pyogrio.read_dataframe(sources_dir / FLOOD_2024, layer=FLOOD_2024_LAYER)
    g = g.set_geometry(shapely.force_2d(g.geometry.values)).to_crs(4674)
    g = g[g.geometry.notna() & ~g.geometry.is_empty]
    if bounds is not None:
        g = g[g.intersects(shapely.box(*bounds))]
    return g[["geometry"]].reset_index(drop=True)


def points_in(pop_dir, year, uf, geom):
    """Population points of a year inside a polygon (lon/lat)."""
    pts = read_points(pop_dir, year, uf, geom.bounds)
    shapely.prepare(geom)
    return pts[shapely.contains_xy(geom, pts.lon.to_numpy(), pts.lat.to_numpy())].reset_index(drop=True)


def flag_within(pts, polygons):
    """Boolean: is each point inside any of the polygons."""
    out = np.zeros(len(pts), bool)
    if len(polygons) and len(pts):
        tree = shapely.STRtree(polygons.geometry.values)
        ip, _ = tree.query(shapely.points(pts.lon.to_numpy(), pts.lat.to_numpy()), predicate="within")
        out[np.unique(ip)] = True
    return out


def max_class(pts, polygons):
    """Highest susceptibility class (classe_num) of the polygons that contain each point; 0 outside every one."""
    out = np.zeros(len(pts), np.int64)
    if len(polygons) and len(pts):
        tree = shapely.STRtree(polygons.geometry.values)
        ip, ig = tree.query(shapely.points(pts.lon.to_numpy(), pts.lat.to_numpy()), predicate="within")
        np.maximum.at(out, ip, polygons.classe_num.to_numpy()[ig].astype(np.int64))
    return out


# --- the case -------------------------------------------------------------------------------------------------
def municipality(case, sgb_dir, sources_dir, pop_dir, boundaries):
    """Hexagons of the municipality: people in 2010 and 2022 (all and inside high susceptibility) and, for a flood
    case, the 2022 people by susceptibility class and flooded or not. Returns (hexes, points_2022, crs)."""
    geom = boundaries.loc[boundaries.cd_mun == case.cd_mun, "geometry"].iloc[0]
    classes = read_classes(sgb_dir, case.uf, case.process, case.cd_mun)
    high = classes[classes.classe_num >= 4]
    crs = boundaries[boundaries.cd_mun == case.cd_mun].estimate_utm_crs()
    flood = read_flood(sources_dir, geom.bounds) if case.flood else None
    frames = []
    for year in YEARS:
        p = points_in(pop_dir, year, case.uf, geom)
        p["year"] = year
        p["high"] = flag_within(p, high)
        if case.flood and year == 2022:
            p["cls"] = max_class(p, classes)
            p["flooded"] = flag_within(p, flood)
        frames.append(p)
    pts = pd.concat(frames, ignore_index=True)
    xy = gpd.GeoSeries(gpd.points_from_xy(pts.lon, pts.lat), crs=4674).to_crs(crs)
    pts["q"], pts["r"] = hex_index(xy.x.to_numpy(), xy.y.to_numpy(), case.hex_m)
    pts["w_high"] = pts.w_pes * pts.high
    h = pts.pivot_table(index=["q", "r"], columns="year", values=["w_pes", "w_high"], aggfunc="sum", fill_value=0)
    h.columns = [f"{'pop' if a == 'w_pes' else 'high'}_{y}" for a, y in h.columns]
    h = h.reset_index()
    hexes = gpd.GeoDataFrame(h, geometry=hex_polygons(h.q.to_numpy(), h.r.to_numpy(), case.hex_m), crs=crs)
    p22 = pts[pts.year == 2022].drop(columns=["year"])
    return hexes, p22, crs, classes, flood


def municipality_table(case, w):
    """The municipality's row of the national table, for the case's process."""
    r = w[(w.cd_mun == case.cd_mun) & (w.process == PROCESSES[case.process])].iloc[0]
    return pd.DataFrame([
        ("People in high-susceptibility areas, 2010", r.pop_2010),
        ("People in high-susceptibility areas, 2022", r.pop_2022),
        ("Change inside high-susceptibility areas", r.change),
        ("Change inside high-susceptibility areas (%)", r.change_pct),
        ("Change in the rest of the municipality (%)", r.change_outside_pct),
        ("Share of the municipality in high-susceptibility areas, 2022 (%)", r.share_2022),
    ], columns=["indicator", "value"])


def state_table(case, w):
    """The state's mapped municipalities for the case's process: totals and the five largest gains."""
    d = w[(w.sigla_uf == case.uf) & (w.process == PROCESSES[case.process])].dropna(subset=["mun_pop_2010"])
    h10, h22, m10, m22 = d.pop_2010.sum(), d.pop_2022.sum(), d.mun_pop_2010.sum(), d.mun_pop_2022.sum()
    faster = (d.change_pct > d.change_outside_pct).sum()
    totals = pd.DataFrame([{"municipalities": len(d), "high_2010": h10, "high_2022": h22,
                            "high_change_pct": (h22 / h10 - 1) * 100,
                            "outside_change_pct": ((m22 - h22) / (m10 - h10) - 1) * 100,
                            "municipalities_high_grew_faster": faster,
                            "municipalities_high_declined": (d.change < 0).sum()}])
    top = d.nlargest(5, "change")[["nm_mun", "pop_2010", "pop_2022", "change", "change_pct", "change_outside_pct"]]
    return totals, top


def flood_crossing(pts, label):
    """People in 2022 by flood susceptibility class and whether the May 2024 flood reached them."""
    t = pts.assign(cls=pts.cls.map(CLASSES)).pivot_table(index="cls", columns="flooded", values="w_pes",
                                                         aggfunc="sum", fill_value=0)
    t = t.reindex(list(CLASSES.values()), fill_value=0).rename(columns={False: "not_flooded", True: "flooded"})
    for c in ("flooded", "not_flooded"):
        if c not in t:
            t[c] = 0.0
    t["total"] = t.flooded + t.not_flooded
    t["pct_of_class_flooded"] = t.flooded / t.total.where(t.total > 0) * 100
    t["pct_of_flooded"] = t.flooded / t.flooded.sum() * 100
    t = t.reset_index().rename(columns={"cls": "susceptibility_class"})
    t.insert(0, "area", label)
    return t[["area", "susceptibility_class", "total", "flooded", "not_flooded", "pct_of_class_flooded",
              "pct_of_flooded"]]


def state_flood(case, sgb_dir, sources_dir, pop_dir, boundaries, municipalities):
    """The 2022 crossing for every municipality of the state with a classed flood map that the extent touches."""
    flood = read_flood(sources_dir)
    mapped = municipalities.cd_mun[(municipalities.sigla_uf == case.uf) &
                                   (municipalities[f"{case.process}_esquema"] == "ordinal")]
    mun = boundaries[boundaries.cd_mun.isin(mapped)]
    mun = mun[mun.intersects(flood.union_all())]
    classes = read_classes(sgb_dir, case.uf, case.process)
    parts = []
    for cd, geom in zip(mun.cd_mun, mun.geometry):
        p = points_in(pop_dir, 2022, case.uf, geom)
        p["cls"] = max_class(p, classes[classes.cd_mun == cd])
        p["flooded"] = flag_within(p, flood[flood.intersects(geom)])
        p["cd_mun"] = cd
        parts.append(p)
    return pd.concat(parts, ignore_index=True), mun


# --- the step ---------------------------------------------------------------------------------------------------
def run(sgb_dir, sources_dir, pop_dir, out, slugs=None):
    """Tables and maps of every case (or of `slugs`). Returns {slug: results} for the report."""
    from . import case_figures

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
        case_figures.draw(case, hexes, boundary, classes, flood, out / "figures" / f"case_{slug}.png")
        results[slug] = r
        print(f"{slug}: ok")
    return results
