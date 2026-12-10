"""Case-study maps: population change inside the municipality, on a hexagon grid, with the high-susceptibility
polygons of the case's process drawn over it. For a case with an observed flood, a second map shows the
susceptibility classes and the extent of the May 2024 flood."""
import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.lines import Line2D
from matplotlib.patches import Patch

from src.figures import style

HEAD, FOOT = 1.35, 0.6
# change in people per hexagon, 2010-2022: decline in greens, growth in oranges, little change in grey
BREAKS = [-np.inf, -500, -100, -20, 20, 100, 500, np.inf]
COLORS = [style.SEQ_GREEN[2], style.SEQ_GREEN[1], style.SEQ_GREEN[0], style.GREY,
          style.SEQ[0], style.SEQ[2], style.SEQ[4]]
LABELS = ["−500 or less", "−500 to −100", "−100 to −20", "−20 to +20", "+20 to +100", "+100 to +500", "+500 or more"]
CLASS_FILL = {4: style.SEQ[1], 3: style.PEACH, 2: style.CREAM}   # flood map classes on the flood panel
PROCESS = {"inundacao": "flood", "movimento_massa": "landslide"}


def frame(hexes, case, classes):
    """Map extent: the whole municipality, or the hexagons where people live (zoom='urban')."""
    if case.zoom == "urban":
        # the built-up city: hexagons with at least 100 people in either year, inside the area the SGB map covers
        dense = hexes[(hexes.pop_2010 >= 100) | (hexes.pop_2022 >= 100)].total_bounds
        mapped = classes.total_bounds
        return (max(dense[0], mapped[0]), max(dense[1], mapped[1]), min(dense[2], mapped[2]), min(dense[3], mapped[3]))
    return tuple(hexes.total_bounds)


def _scale_km(bounds):
    width_km = (bounds[2] - bounds[0]) / 1000
    return next(k for k in (20, 10, 5, 2, 1) if k <= width_km / 5)


def change_map(ax, case, hexes, boundary, high, bounds):
    d = hexes.pop_2022 - hexes.pop_2010
    cls = np.digitize(d, BREAKS[1:-1])
    boundary.plot(ax=ax, color=style.LAND, edgecolor="none")
    hexes.plot(ax=ax, color=[COLORS[i] for i in cls], edgecolor="white", linewidth=0.15)
    high.boundary.plot(ax=ax, color=style.INK, linewidth=0.35)
    boundary.boundary.plot(ax=ax, color=style.INK, linewidth=0.9)
    style.map_axes(ax, bounds, pad=800)
    style.scalebar(ax, _scale_km(bounds), loc=(0.84, 0.03))


def flood_map(ax, classes, flood, boundary, bounds):
    boundary.plot(ax=ax, color=style.LAND, edgecolor="none")
    for c, fill in CLASS_FILL.items():
        g = classes[classes.classe_num == c]
        if len(g):
            g.plot(ax=ax, color=fill, edgecolor="none")
    flood.clip(boundary).plot(ax=ax, color=style.INK, alpha=0.45, edgecolor="none")
    boundary.boundary.plot(ax=ax, color=style.INK, linewidth=0.9)
    style.map_axes(ax, bounds, pad=800)


def draw(case, hexes, boundary, classes, flood, path):
    """One map (or two, with the observed flood) for a case. Every layer comes in in lon/lat and is drawn in the
    hexagons' UTM projection."""
    crs = hexes.crs
    boundary = boundary.to_crs(crs)
    classes = classes.to_crs(crs)
    high = classes[classes.classe_num >= 4]
    bounds = frame(hexes, case, classes)
    panels = 2 if case.flood else 1
    aspect = (bounds[3] - bounds[1]) / (bounds[2] - bounds[0])
    W = 9.5
    map_w = (W - 0.4) / panels
    map_h = min(max(map_w * aspect, 4.2), 7.5)
    legend_h = 1.15
    head = HEAD + (0.3 if case.flood else 0)
    H = head + map_h + legend_h + FOOT
    fig = plt.figure(figsize=(W, H))
    y0 = (FOOT + legend_h) / H
    axes = [fig.add_axes([0.02 + i * (map_w / W), y0, map_w / W - 0.01, map_h / H]) for i in range(panels)]
    change_map(axes[0], case, hexes, boundary, high, bounds)
    if case.flood:
        flood_map(axes[1], classes, flood.to_crs(crs), boundary, bounds)
        for ax, t in zip(axes, ["Population change, 2010–2022", "Flood map and the flood of May 2024"]):
            ax.set_title(t, loc="left", fontsize=10.5, fontweight="semibold", color=style.INK, pad=4)
    handles = [Patch(facecolor=c, edgecolor="none", label=lab) for c, lab in zip(COLORS, LABELS)]
    leg = fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.035, (FOOT + legend_h - 0.05) / H), ncol=4,
                     fontsize=8, title=f"Change in people per hexagon ({case.hex_m:g} m), 2010–2022", title_fontsize=8.5,
                     alignment="left", handlelength=1.2, columnspacing=1.2)
    leg.get_title().set_fontweight("semibold")
    extra = [Line2D([], [], color=style.INK, lw=0.8, label=f"High {PROCESS[case.process]} susceptibility (SGB)")]
    if case.flood:
        extra += [Patch(facecolor=CLASS_FILL[4], label="High"), Patch(facecolor=CLASS_FILL[3], label="Medium"),
                  Patch(facecolor=CLASS_FILL[2], label="Low"),
                  Patch(facecolor=style.INK, alpha=0.45, label="Flooded, 6 May 2024")]
    fig.legend(handles=extra, loc="upper left", bbox_to_anchor=(0.035 + (0.5 if case.flood else 0.62),
               (FOOT + legend_h - 0.05) / H), ncol=1, fontsize=8, handlelength=1.4, labelspacing=0.35)
    style.header(fig, case.title, f"{case.city} ({case.uf}). Census population placed on the census addresses, "
                                  f"2010 and 2022, in hexagons of {case.hex_m:g} m.")
    note = style.SOURCE
    if case.flood:
        note = note.replace(" Own calculations.", " Flood: Possantti et al. (2024).")
    style.footer(fig, note)
    style.save(fig, path)
