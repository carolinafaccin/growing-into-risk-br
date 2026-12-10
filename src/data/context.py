"""Context layers for the case maps: the observed May 2024 flood and the water bodies."""
import pyogrio
import shapely

# Possantti et al. (2024), database of the May 2024 flood in the Guaíba hydrographic region (v1.4, January 2025)
FLOOD_2024 = "possantti/cheias_rhguaiba_2024/v1.4/t0/cheias_rhguaiba_2024_db_v14.gpkg"
FLOOD_2024_LAYER = "rhguaiba_planet-skysat_inundacao_obs_20240506"   # Planet and SkySat, 6 May 2024, whole region
# IBGE, continuous cartographic base at 1:250,000 (BC250, 2017): water bodies (rivers wide enough to be mapped as
# areas, lakes, lagoons, reservoirs) and the islands inside them
WATER = "ibge/hidrografia/2017/t0/hid_trecho_massa_dagua_a.shp"
ISLANDS = "ibge/hidrografia/2017/t0/hid_ilha_a.shp"


def read_flood(sources_dir, bounds=None):
    """The observed flood extent of 6 May 2024 (SIRGAS 2000 lon/lat, 2D), optionally cut to a lon/lat box."""
    g = pyogrio.read_dataframe(sources_dir / FLOOD_2024, layer=FLOOD_2024_LAYER)
    g = g.set_geometry(shapely.force_2d(g.geometry.values)).to_crs(4674)
    g = g[g.geometry.notna() & ~g.geometry.is_empty]
    if bounds is not None:
        g = g[g.intersects(shapely.box(*bounds))]
    return g[["geometry"]].reset_index(drop=True)


def read_water(sources_dir, bounds):
    """Water bodies inside a lon/lat box (SIRGAS 2000), without the islands inside them: the BC250 draws a river and
    its islands as one water polygon (as in the Jacuí delta, at Porto Alegre) and the islands in a layer apart."""
    def read(path):
        g = pyogrio.read_dataframe(sources_dir / path, bbox=tuple(bounds), columns=[])
        g = g.set_crs(4674, allow_override=True)
        return g[g.geometry.notna() & ~g.geometry.is_empty]

    water, islands = read(WATER), read(ISLANDS)
    if len(islands):
        water = water.set_geometry(water.geometry.difference(islands.union_all()))
        water = water[~water.geometry.is_empty]
    return water[["geometry"]].reset_index(drop=True)
