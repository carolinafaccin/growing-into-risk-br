"""Case-study maps: population change inside the municipality, on a hexagon grid, with the high-susceptibility
areas of the case's process hatched over it and the water bodies filled. When the map frames only the built-up part
of the municipality, a locator map in a corner shows the whole municipality and the frame. For a case with an
observed flood, a second map shows the susceptibility classes and the extent of the May 2024 flood."""
import matplotlib as mpl
import matplotlib.pyplot as plt
import numpy as np
from matplotlib.patches import Patch, Rectangle

from src.figures import style

HEAD, FOOT = 1.35, 0.6
# change in people per hexagon, 2010-2022: decline in greens, growth in oranges, little change in grey
BREAKS = [-np.inf, -500, -100, -20, 20, 100, 500, np.inf]
COLORS = [style.SEQ_GREEN[2], style.SEQ_GREEN[1], style.SEQ_GREEN[0], style.GREY,
          style.SEQ[0], style.SEQ[2], style.SEQ[4]]
LABELS = ["−500 or less", "−500 to −100", "−100 to −20", "−20 to +20", "+20 to +100", "+100 to +500", "+500 or more"]
CLASS_FILL = {4: style.SEQ[1], 3: style.PEACH, 2: style.CREAM}   # flood map classes on the flood panel
PROCESS = {"inundacao": "flood", "movimento_massa": "landslide"}
WATER = "#C9DCE3"      # water bodies: a pale blue, apart from the greens of the population decline
HATCH = "//////"       # high-susceptibility areas
FRAME_LW = 0.8         # neatline around each map
PAD = 800              # metres around the framed extent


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


def _map_axes(ax, bounds):
    """Equal-aspect map limited to bounds plus PAD, with a thin neatline instead of axes."""
    style.map_axes(ax, bounds, pad=PAD)
    _neatline(ax)


def _neatline(ax):
    """Axes on, but only as a frame: no ticks, labels or grid."""
    ax.set_axis_on()
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_xlabel("")
    ax.set_ylabel("")
    ax.grid(False)
    for s in ax.spines.values():
        s.set_visible(True)
        s.set_color(style.INK)
        s.set_linewidth(FRAME_LW)


def _water(ax, water):
    if water is not None and len(water):
        water.plot(ax=ax, color=WATER, edgecolor="none")


def change_map(ax, hexes, boundary, high, water, bounds):
    d = hexes.pop_2022 - hexes.pop_2010
    cls = np.digitize(d, BREAKS[1:-1])
    boundary.plot(ax=ax, color=style.LAND, edgecolor="none")
    _water(ax, water)
    hexes.plot(ax=ax, color=[COLORS[i] for i in cls], edgecolor="white", linewidth=0.15)
    if len(high):
        merged = high.dissolve()
        merged.plot(ax=ax, facecolor="none", edgecolor=style.INK, hatch=HATCH, linewidth=0)
        merged.boundary.plot(ax=ax, color=style.INK, linewidth=0.35)
    boundary.boundary.plot(ax=ax, color=style.INK, linewidth=0.9)
    _map_axes(ax, bounds)
    style.scalebar(ax, _scale_km(bounds), loc=(0.82, 0.04))


def flood_map(ax, classes, flood, boundary, water, bounds):
    boundary.plot(ax=ax, color=style.LAND, edgecolor="none")
    _water(ax, water)
    for c, fill in CLASS_FILL.items():
        g = classes[classes.classe_num == c]
        if len(g):
            g.plot(ax=ax, color=fill, edgecolor="none")
    flood.clip(boundary).plot(ax=ax, color=style.INK, alpha=0.45, edgecolor="none")
    boundary.boundary.plot(ax=ax, color=style.INK, linewidth=0.9)
    _map_axes(ax, bounds)


def locator(ax, boundary, water, bounds, corner):
    """Small map of the whole municipality in a corner of ax, with the main map's frame drawn on it."""
    size = 0.27
    x = 0.015 if corner.endswith("left") else 1 - size - 0.015
    y = 1 - size - 0.015 if corner.startswith("upper") else 0.015
    inset = ax.inset_axes([x, y, size, size])
    bx = boundary.total_bounds
    side = max(bx[2] - bx[0], bx[3] - bx[1]) * 1.08          # a square view, so the inset is square
    cx, cy = (bx[0] + bx[2]) / 2, (bx[1] + bx[3]) / 2
    inset.set_facecolor("white")
    boundary.plot(ax=inset, color=style.LAND, edgecolor=style.INK, linewidth=0.5)
    _water(inset, water)
    minx, miny, maxx, maxy = bounds
    inset.add_patch(Rectangle((minx - PAD, miny - PAD), maxx - minx + 2 * PAD, maxy - miny + 2 * PAD,
                              facecolor="none", edgecolor=style.ORANGE, linewidth=1.3, zorder=5))
    inset.set_xlim(cx - side / 2, cx + side / 2)
    inset.set_ylim(cy - side / 2, cy + side / 2)
    inset.set_aspect("equal")
    _neatline(inset)
    return inset


def draw(case, hexes, boundary, classes, flood, water, path):
    """One map (or two, with the observed flood) for a case. Every layer comes in in lon/lat and is drawn in the
    hexagons' UTM projection."""
    with mpl.rc_context({"hatch.linewidth": 0.45}):
        _draw(case, hexes, boundary, classes, flood, water, path)


def _draw(case, hexes, boundary, classes, flood, water, path):
    crs = hexes.crs
    boundary = boundary.to_crs(crs)
    classes = classes.to_crs(crs)
    water = water.to_crs(crs) if water is not None else None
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
    change_map(axes[0], hexes, boundary, high, water, bounds)
    if case.zoom == "urban":
        locator(axes[0], boundary, water, bounds, case.locator)
    if case.flood:
        flood_map(axes[1], classes, flood.to_crs(crs), boundary, water, bounds)
        for ax, t in zip(axes, ["Population change, 2010–2022", "Flood map and the flood of May 2024"]):
            ax.set_title(t, loc="left", fontsize=10.5, fontweight="semibold", color=style.INK, pad=4)
    handles = [Patch(facecolor=c, edgecolor="none", label=lab) for c, lab in zip(COLORS, LABELS)]
    leg = fig.legend(handles=handles, loc="upper left", bbox_to_anchor=(0.035, (FOOT + legend_h - 0.05) / H), ncol=4,
                     fontsize=8, title=f"Change in people per hexagon ({case.hex_m:g} m), 2010–2022", title_fontsize=8.5,
                     alignment="left", handlelength=1.2, columnspacing=1.2)
    leg.get_title().set_fontweight("semibold")
    extra = [Patch(facecolor="white", edgecolor=style.INK, hatch=HATCH, linewidth=0.35,
                   label=f"High {PROCESS[case.process]} susceptibility (SGB)")]
    if water is not None and len(water):
        extra.append(Patch(facecolor=WATER, edgecolor="none", label="Water (IBGE)"))
    if case.zoom == "urban":
        extra.append(Patch(facecolor="none", edgecolor=style.ORANGE, linewidth=1.3, label="Area shown (locator map)"))
    if case.flood:   # second column: the classes of the flood map
        extra += [Patch(facecolor=style.INK, alpha=0.45, label="Flooded, 6 May 2024"),
                  Patch(facecolor=CLASS_FILL[4], label="Flood map: high"),
                  Patch(facecolor=CLASS_FILL[3], label="Flood map: medium"),
                  Patch(facecolor=CLASS_FILL[2], edgecolor=style.GREY, linewidth=0.5, label="Flood map: low")]
    fig.legend(handles=extra, loc="upper left", bbox_to_anchor=(0.035 + (0.5 if case.flood else 0.62),
               (FOOT + legend_h - 0.05) / H), ncol=2 if case.flood else 1, fontsize=8, handlelength=1.4,
               labelspacing=0.35, columnspacing=1.2)
    style.header(fig, case.title, f"{case.city} ({case.uf}). Census population placed on the census addresses, "
                                  f"2010 and 2022, in hexagons of {case.hex_m:g} m.")
    if case.flood:   # the long source line, shortened to fit the flood credit
        note = ("Source: SGB maps (harmonized); IBGE censuses 2010 and 2022, CNEFE and BC250 water. "
                "Flood: Possantti et al. (2024).")
    else:
        note = style.SOURCE.replace(" Own calculations.", " Water: IBGE BC250. Own calculations.")
    style.footer(fig, note)
    style.save(fig, path)
