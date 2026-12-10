import numpy as np
import shapely

from src.cases.hexagons import hex_index, hex_polygons


def test_every_point_falls_in_its_hexagon():
    rng = np.random.default_rng(0)
    x, y = rng.uniform(-5_000, 5_000, 500), rng.uniform(-5_000, 5_000, 500)
    q, r = hex_index(x, y, 400)
    polys = hex_polygons(q, r, 400)
    assert all(p.buffer(1e-6).contains(shapely.Point(a, b)) for p, a, b in zip(polys, x, y))
