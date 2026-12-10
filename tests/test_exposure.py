import geopandas as gpd
import pandas as pd
from shapely.geometry import box

from src.analysis.exposure import sum_inside, wide


def test_point_in_overlapping_polygons_counts_once():
    pts = pd.DataFrame({"lon": [0.5, 0.5, 5.0], "lat": [0.5, 0.5, 5.0], "w_people": [2.0, 3.0, 7.0]})
    polys = gpd.GeoDataFrame({"cd_mun": ["A", "A", "B"]}, geometry=[box(0, 0, 1, 1), box(0, 0, 2, 2), box(4, 4, 6, 6)])
    s = sum_inside(pts, polys, "cd_mun")
    assert s["A"] == 5.0 and s["B"] == 7.0


def test_wide_fills_mapped_municipalities_without_people_in_high_areas():
    long = pd.DataFrame({
        "cd_mun": ["A", "A", "A", "A", "B", "B"],
        "year": [2010, 2022, 2010, 2022, 2010, 2022],
        "process": ["total", "total", "inundacao", "inundacao", "total", "total"],
        "population": [100.0, 150.0, 10.0, 30.0, 50.0, 40.0]})
    mun = pd.DataFrame({"cd_mun": ["A", "B"], "nm_mun": ["a", "b"], "sigla_uf": ["RS", "RS"],
                        "inundacao_esquema": ["ordinal", "ordinal"], "movimento_massa_esquema": [None, None]})
    w = wide(long, mun).set_index("cd_mun")
    assert w.loc["A", "change"] == 20 and w.loc["A", "change_pct"] == 200
    assert w.loc["A", "change_outside"] == 30  # 90 -> 120
    assert w.loc["B", "pop_2022"] == 0 and w.loc["B", "process"] == "flood"
