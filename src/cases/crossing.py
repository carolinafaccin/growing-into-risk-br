"""Case studies: a state and one of its municipalities, looked at inside the city.

For the municipality, the population points of 2010 and 2022 are binned into hexagons (in metres, in the UTM zone
of the city), keeping apart the people inside the high-susceptibility polygons of the case's process. For a case
with an observed flood extent, the 2022 points are also crossed with the extent and with every susceptibility
class of the flood map, in the municipality and in every mapped municipality of the state the extent touches.
"""
import geopandas as gpd
import numpy as np
import pandas as pd
import shapely

from src.cases.hexagons import hex_index, hex_polygons
from src.config import PROCESSES, YEARS
from src.data.context import read_flood
from src.data.population import points_in
from src.data.sgb import read_classes

CLASSES = {4: "high", 3: "medium", 2: "low", 0: "not classed"}        # classe_num of the SGB maps; 0: outside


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
    pts["w_high"] = pts.w_people * pts.high
    h = pts.pivot_table(index=["q", "r"], columns="year", values=["w_people", "w_high"], aggfunc="sum", fill_value=0)
    h.columns = [f"{'pop' if a == 'w_people' else 'high'}_{y}" for a, y in h.columns]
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
    t = pts.assign(cls=pts.cls.map(CLASSES)).pivot_table(index="cls", columns="flooded", values="w_people",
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
