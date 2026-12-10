"""Context layers for the cases: the observed May 2024 flood."""
import pyogrio
import shapely

# Possantti et al. (2024), database of the May 2024 flood in the Guaíba hydrographic region (v1.4, January 2025)
FLOOD_2024 = "possantti/cheias_rhguaiba_2024/v1.4/t0/cheias_rhguaiba_2024_db_v14.gpkg"
FLOOD_2024_LAYER = "rhguaiba_planet-skysat_inundacao_obs_20240506"   # Planet and SkySat, 6 May 2024, whole region


def read_flood(sources_dir, bounds=None):
    """The observed flood extent of 6 May 2024 (SIRGAS 2000 lon/lat, 2D), optionally cut to a lon/lat box."""
    g = pyogrio.read_dataframe(sources_dir / FLOOD_2024, layer=FLOOD_2024_LAYER)
    g = g.set_geometry(shapely.force_2d(g.geometry.values)).to_crs(4674)
    g = g[g.geometry.notna() & ~g.geometry.is_empty]
    if bounds is not None:
        g = g[g.intersects(shapely.box(*bounds))]
    return g[["geometry"]].reset_index(drop=True)

