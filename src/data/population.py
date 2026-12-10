"""Population points: the census population of 2010 and 2022 placed on the census addresses (lon, lat, w_people)."""
import pyarrow.dataset as ds
import shapely

from src.config import UF_CODES


def read_points(pop_dir, year, uf, bbox):
    """Population points of a state inside bbox (lon/lat, SIRGAS 2000): lon, lat, w_people."""
    xmin, ymin, xmax, ymax = bbox
    f = ds.field
    t = ds.dataset(pop_dir / str(year) / f"points_uf={UF_CODES[uf]}.parquet").to_table(
        columns=["lon", "lat", "w_people"],
        filter=(f("lon") >= xmin) & (f("lon") <= xmax) & (f("lat") >= ymin) & (f("lat") <= ymax))
    return t.to_pandas()


def points_in(pop_dir, year, uf, geom):
    """Population points of a year inside a polygon (lon/lat)."""
    pts = read_points(pop_dir, year, uf, geom.bounds)
    shapely.prepare(geom)
    return pts[shapely.contains_xy(geom, pts.lon.to_numpy(), pts.lat.to_numpy())].reset_index(drop=True)
