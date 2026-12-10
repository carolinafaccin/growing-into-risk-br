"""SGB susceptibility maps, from the harmonized base (one parquet per theme and state)."""
import geopandas as gpd

from src.config import HIGH, THEME


def read_high(sgb_dir, uf, process):
    """High-susceptibility polygons of a process in a state (empty if the state has no such map)."""
    f = sgb_dir / f"suscetibilidade_{THEME[process]}_{uf}.parquet"
    if not f.exists():
        return gpd.GeoDataFrame(columns=["cd_mun", "geometry"], geometry="geometry", crs=4674)
    g = gpd.read_parquet(f, columns=["cd_mun", "processo", "classe_num", "geometry"],
                         filters=[("processo", "==", process), ("classe_num", ">=", HIGH)])
    return g[["cd_mun", "geometry"]].reset_index(drop=True)


def read_classes(sgb_dir, uf, process, cd_mun=None):
    """Every classed polygon (classe_num 2-4) of a process in a state, or in one municipality."""
    filters = [("processo", "==", process), ("esquema", "==", "ordinal")]
    if cd_mun is not None:
        filters.append(("cd_mun", "==", cd_mun))
    g = gpd.read_parquet(sgb_dir / f"suscetibilidade_{THEME[process]}_{uf}.parquet",
                         columns=["cd_mun", "classe_num", "geometry"], filters=filters)
    return g.reset_index(drop=True)
