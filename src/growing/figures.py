"""Figures in the project's visual identity (brand palette, Source Code Pro)."""
import geopandas as gpd
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shapely
from matplotlib.lines import Line2D

from . import style

CRS = 5880  # SIRGAS 2000 / Brazil Polyconic, for the national map
HEAD, FOOT = 1.35, 0.6
PROCESSES = {"flood": "Flood", "landslide": "Landslide"}
# change in the population living in high-susceptibility areas, 2010-2022 (validated: CVD dE 8.6 worst pair)
DECLINED, SLOWER, FASTER = "#6E9A4D", "#F0A07A", "#8E300B"
Y2010, Y2022 = style.SAGE_D, style.ORANGE
REGIONS = {"1": "North", "2": "Northeast", "3": "Southeast", "4": "South", "5": "Center-West"}


def _fmt(n):
    return f"{n:,.0f}"


def _legend(fig, handles, x, y, title=None, **kw):
    opts = dict(loc="upper left", bbox_to_anchor=(x, y), fontsize=8.5, title_fontsize=9, handlelength=1.2,
                alignment="left", labelspacing=0.7)
    opts.update(kw)
    leg = fig.legend(handles=handles, title=title, **opts)
    if title:
        leg.get_title().set_fontweight("semibold")
    return leg


def classify(w):
    """declined / grew slower than the rest of the municipality / grew faster (None: nobody in high-susceptibility areas)."""
    out10 = w.mun_pop_2010 - w.pop_2010
    out22 = w.mun_pop_2022 - w.pop_2022
    inside = np.where(w.pop_2010 > 0, w.pop_2022 / w.pop_2010.where(w.pop_2010 > 0), np.inf)
    outside = np.where(out10 > 0, out22 / out10.where(out10 > 0), 1.0)
    c = np.select([w.change < 0, inside > outside], ["declined", "faster"], "slower")
    return pd.Series(np.where((w.pop_2010 == 0) & (w.pop_2022 == 0), None, c), index=w.index)


def map_change(w, mun, states, out):
    """Where the population in high-susceptibility areas grew, by municipality: one map per process."""
    W, H = 9.5, 7.4
    fig = plt.figure(figsize=(W, H))
    pts = mun.set_index("cd_mun").geometry.representative_point()
    vmax = w.pop_2022.max()
    size = lambda n: 4 + 520 * n / vmax  # noqa: E731  marker area, proportional to people
    colors = {"declined": DECLINED, "slower": SLOWER, "faster": FASTER}
    minx, miny, maxx, maxy = states.total_bounds
    for i, (p, label) in enumerate(PROCESSES.items()):
        ax = fig.add_axes([0.01 + i * 0.495, (FOOT + 0.85) / H, 0.48, 1 - (HEAD + FOOT + 0.95) / H])
        states.plot(ax=ax, color=style.LAND, edgecolor="white", linewidth=0.6)
        d = w[w.process == p].assign(cls=lambda t: classify(t)).dropna(subset=["cls"])
        d = d.join(pts.rename("pt"), on="cd_mun").sort_values("pop_2022", ascending=False)
        ax.scatter([g.x for g in d.pt], [g.y for g in d.pt], s=size(d.pop_2022), c=d.cls.map(colors),
                   edgecolor="white", linewidth=0.5, zorder=3)
        style.map_axes(ax, (minx, miny, maxx, maxy), pad=50_000)
        n = d.cls.value_counts()
        ax.set_title(f"{label}: {len(d)} municipalities", loc="left", fontsize=10.5, fontweight="semibold",
                     color=style.INK, pad=2)
        ax.text(0.0, -0.02, f"faster {n.get('faster', 0)} · slower {n.get('slower', 0)} · declined {n.get('declined', 0)}",
                transform=ax.transAxes, fontsize=8, color=style.MUTED, va="top")
    dot = lambda c, lab, ms=8: Line2D([], [], marker="o", ls="", color=c, markersize=ms, label=lab)  # noqa: E731
    _legend(fig, [dot(FASTER, "Grew faster than the rest of the municipality"),
                  dot(SLOWER, "Grew, but slower than the rest"), dot(DECLINED, "Declined")],
            0.03, (FOOT + 0.75) / H, ncol=1, labelspacing=0.4)
    ref = [r for r in (1_000, 10_000, 100_000) if r < vmax]
    _legend(fig, [Line2D([], [], marker="o", ls="", color=style.GREY, markersize=np.sqrt(size(r)), label=_fmt(r))
                  for r in ref], 0.58, (FOOT + 0.75) / H, "People in high-susceptibility areas, 2022",
            ncol=len(ref), columnspacing=1.8, borderaxespad=0)
    style.header(fig, "Where more people moved into high-susceptibility areas",
                 "Population living in high susceptibility areas of the SGB maps, 2010 to 2022,\n"
                 "compared with the growth in the rest of the same municipality.")
    style.footer(fig)
    style.save(fig, out)


def top_municipalities(w, out, n=10):
    """Municipalities with the most people in high-susceptibility areas: 2010 and 2022."""
    W = 9.5
    H = HEAD + FOOT + 1.3 + 2 * n * 0.27
    fig, axes = plt.subplots(2, 1, figsize=(W, H))
    fig.subplots_adjust(left=0.27, right=0.86, top=1 - (HEAD + 0.5) / H, bottom=(FOOT + 0.35) / H, hspace=0.32)
    for ax, (p, label) in zip(axes, PROCESSES.items()):
        d = w[(w.process == p) & (w.pop_2022 > 0)].nlargest(n, "pop_2022").iloc[::-1]
        y = np.arange(len(d))
        for i, (_, r) in enumerate(d.iterrows()):
            ax.plot([r.pop_2010, r.pop_2022], [i, i], color=style.GREY, lw=3, solid_capstyle="round", zorder=1)
            txt = f"{r.change:+,.0f}" + (f" ({r.change_pct:+.0f}%)" if np.isfinite(r.change_pct) else "")
            ax.annotate(txt, (max(r.pop_2010, r.pop_2022), i), xytext=(9, 0), textcoords="offset points",
                        va="center", fontsize=8, color=style.MUTED)
        ax.scatter(d.pop_2010, y, s=42, color=Y2010, edgecolor="white", linewidth=1.2, zorder=3)
        ax.scatter(d.pop_2022, y, s=42, color=Y2022, edgecolor="white", linewidth=1.2, zorder=3)
        ax.set_yticks(y)
        ax.set_yticklabels([f"{m} ({uf})" for m, uf in zip(d.nm_mun, d.sigla_uf)], fontsize=8.5)
        ax.tick_params(axis="y", length=0)
        ax.spines["left"].set_visible(False)
        ax.grid(axis="y", visible=False)
        ax.set_xlim(0, d[["pop_2010", "pop_2022"]].max().max() * 1.05)
        ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: _fmt(v)))
        ax.set_title(label, loc="left", fontsize=10.5, fontweight="semibold", color=style.INK)
    axes[-1].set_xlabel("People in high-susceptibility areas")
    _legend(fig, [Line2D([], [], marker="o", ls="", color=Y2010, markersize=7, label="2010"),
                  Line2D([], [], marker="o", ls="", color=Y2022, markersize=7, label="2022")],
            0.035, 1 - (HEAD - 0.05) / H, ncol=2, columnspacing=1.6)
    style.header(fig, "The municipalities with the most people in high-susceptibility areas",
                 f"Top {n} by population in high susceptibility areas in 2022; change since 2010.")
    style.footer(fig)
    style.save(fig, out)


def growth_by_state(w):
    """Growth 2010-2022 inside and outside high-susceptibility areas, by state and for all mapped municipalities."""
    w = w.dropna(subset=["mun_pop_2010", "mun_pop_2022"])
    cols = ["pop_2010", "pop_2022", "mun_pop_2010", "mun_pop_2022"]
    g = w.groupby(["process", "sigla_uf"])[cols].sum()
    tot = w.groupby("process")[cols].sum()
    tot.index = pd.MultiIndex.from_product([tot.index, ["All"]], names=["process", "sigla_uf"])
    g = pd.concat([g, tot])
    g["inside"] = (g.pop_2022 / g.pop_2010 - 1) * 100
    g["outside"] = ((g.mun_pop_2022 - g.pop_2022) / (g.mun_pop_2010 - g.pop_2010) - 1) * 100
    return g.reset_index()


def inside_outside(w, out, min_people=1_000):
    """Population growth inside vs outside high-susceptibility areas, by state."""
    g = growth_by_state(w)
    g = g[g.pop_2010 >= min_people]
    code = w.drop_duplicates("sigla_uf").set_index("sigla_uf").cd_mun.str[0]
    ufs = sorted(set(g.sigla_uf) - {"All"}, key=lambda u: (code[u], u))
    # rows top to bottom: the total, then each region as a header followed by its states
    rows = [("All", "All mapped municipalities")]
    for reg in sorted({code[u] for u in ufs}):
        rows.append((None, REGIONS[reg]))
        rows += [(u, u) for u in ufs if code[u] == reg]
    W, H = 9.5, HEAD + FOOT + 1.25 + 0.26 * len(rows)
    fig, axes = plt.subplots(1, 2, figsize=(W, H), sharey=True)
    fig.subplots_adjust(left=0.2, right=0.97, top=1 - (HEAD + 0.45) / H, bottom=(FOOT + 0.7) / H, wspace=0.12)
    lo = min(g.inside.min(), g.outside.min(), -10)
    hi = max(g.inside.max(), g.outside.max(), 10)
    n = len(rows)
    for ax, (p, label) in zip(axes, PROCESSES.items()):
        d = g[g.process == p].set_index("sigla_uf")
        for i, (u, _) in enumerate(rows):
            y = n - 1 - i
            if u is None or u not in d.index:
                continue
            r = d.loc[u]
            ax.plot([r.outside, r.inside], [y, y], color=style.GREY, lw=2.5, zorder=1)
            ax.scatter(r.outside, y, s=40, color=style.SAGE_D, edgecolor="white", linewidth=1.2, zorder=3)
            ax.scatter(r.inside, y, s=40, color=FASTER, edgecolor="white", linewidth=1.2, zorder=3)
        ax.axvline(0, color=style.MUTED, lw=0.8, zorder=0)
        ax.set_xlim(lo - 5, hi + 5)
        ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:+.0f}%" if v else "0"))
        ax.set_title(label, loc="left", fontsize=10.5, fontweight="semibold", color=style.INK)
        ax.grid(axis="y", visible=False)
        ax.tick_params(axis="y", length=0)
        ax.spines["left"].set_visible(False)
        ax.axhspan(n - 1.5, n - 0.5, color=style.CREAM, zorder=0)
    axes[0].set_yticks(range(n))
    axes[0].set_yticklabels([t for _, t in rows][::-1], fontsize=8.5)
    for tick, (u, _) in zip(axes[0].get_yticklabels(), rows[::-1]):
        if u in ("All", None):
            tick.set_fontweight("semibold")
        if u is None:
            tick.set_color(style.INK)
    axes[0].set_ylim(-0.6, n - 0.4)
    fig.supxlabel("Population change, 2010–2022", fontsize=9, color=style.MUTED, y=(FOOT + 0.1) / H)
    _legend(fig, [Line2D([], [], marker="o", ls="", color=FASTER, markersize=7, label="Inside high-susceptibility areas"),
                  Line2D([], [], marker="o", ls="", color=style.SAGE_D, markersize=7, label="Rest of the municipality")],
            0.035, 1 - (HEAD - 0.05) / H, ncol=2, columnspacing=1.6)
    style.header(fig, "Population growth inside and outside high-susceptibility areas",
                 f"Mapped municipalities, by state (states with at least {_fmt(min_people)} people in high-susceptibility areas in 2010).")
    style.footer(fig)
    style.save(fig, out)


def draw_all(sgb, out):
    style.setup()
    w = pd.read_csv(out / "tables" / "population_high_susceptibility.csv", dtype={"cd_mun": str}, encoding="utf-8")
    b = gpd.read_parquet(sgb / "malha_municipal_ibge_2024.parquet")[["cd_mun", "geometry"]].to_crs(CRS)
    # simplify as a coverage (shared edges stay shared), then merge into states for the background
    states = b.assign(uf=b.cd_mun.str[:2], geometry=shapely.coverage_simplify(b.geometry.values, 2_000))
    states = states.dissolve("uf").reset_index()
    figs = out / "figures"
    map_change(w, b[b.cd_mun.isin(w.cd_mun)], states, figs / "map_change.png")
    top_municipalities(w, figs / "top_municipalities.png")
    inside_outside(w, figs / "inside_outside.png")
    growth_by_state(w).round(2).to_csv(out / "tables" / "growth_by_state.csv", index=False, encoding="utf-8")
