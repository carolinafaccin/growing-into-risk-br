"""Hexagon grid (pointy top), in projected metres."""
import numpy as np
import shapely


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
