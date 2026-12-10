"""docs/cases.md, written from the case tables in outputs_dir/growing-into-risk-br/tables/cases. Every number in the
text comes from those tables; rerun `python pipeline.py --only cases` after changing the method."""
import pandas as pd

from src.cases.definitions import CASES

PROCESS = {"inundacao": "flood", "movimento_massa": "landslide"}

INTRO = """# Case studies

Four places where the national table points to something worth a closer look: one state and one municipality each,
with a map of the municipality. A *high-susceptibility area* is the part of a municipality that the SGB map
classifies as high susceptibility to the process in question (flooding, or landslides and other mass movements).
The maps show the change in population between 2010 and 2022 on a hexagon grid, with the high-susceptibility areas
hatched over it and the water bodies filled. Where a map frames only the built-up part of the municipality, a
locator map in a corner shows the whole municipality and the area shown.

The tables and the hexagon grids are in `outputs_dir/growing-into-risk-br/tables/cases` after a run of
`python pipeline.py --only cases`; the figures, in `docs/img`.
"""

TEXT = {
    "sc_itajai": "Santa Catarina is the only state where the population in high flood susceptibility areas grew by "
                 "more than 30%. Itajaí, at the mouth of the Itajaí-Açu, added more people to them than any other "
                 "mapped municipality in Brazil: most of the city lies on the floodplain, so growth there is growth "
                 "in the high-susceptibility area.",
    "rs_porto_alegre": "Porto Alegre lost population between the censuses, in the high flood susceptibility areas "
                       "too. The flood of May 2024 tests the map: the second panel and the last table cross the 2022 "
                       "population with the flood extent observed on 6 May 2024 (Possantti et al., 2024).",
    "rj_petropolis": "Petrópolis lost population between 2010 and 2022, after the landslides of 2011 and before those "
                     "of 2022, but not in its high landslide susceptibility areas.",
    "am_manaus": "Manaus has a small share of its people in high landslide susceptibility areas, but that share is "
                 "growing much faster than the rest of the city.",
}


def _n(v):
    return f"{v:,.0f}"


def _pct(v):
    return "–" if pd.isna(v) else f"{v:+.1f}%"


def _md(df):
    cols = list(df.columns)
    lines = ["| " + " | ".join(cols) + " |", "| " + " | ".join("---" if i == 0 else "---:" for i in range(len(cols))) + " |"]
    lines += ["| " + " | ".join(str(v) for v in row) + " |" for row in df.itertuples(index=False)]
    return "\n".join(lines)


def section(slug, tables):
    case = CASES[slug]
    proc = PROCESS[case.process]
    m = pd.read_csv(tables / f"{slug}_municipality.csv", encoding="utf-8").set_index("indicator").value
    s = pd.read_csv(tables / f"{slug}_state.csv", encoding="utf-8").iloc[0]
    top = pd.read_csv(tables / f"{slug}_state_top5.csv", encoding="utf-8")
    h10, h22 = m.iloc[0], m.iloc[1]
    out = [f"## {case.state} and {case.city}", "", TEXT[slug], "",
           f"![{case.title}](img/case_{slug}.png)", "",
           f"**{case.city}.** People in high {proc} susceptibility areas went from {_n(h10)} in 2010 to {_n(h22)} in "
           f"2022 ({_pct(m.iloc[3])}), against {_pct(m.iloc[4])} in the rest of the municipality. In 2022, "
           f"{m.iloc[5]:.1f}% of the municipality's population lived in them.", "",
           f"**{case.state}.** In the {int(s.municipalities)} municipalities of the state with a {proc} map, people "
           f"in high-susceptibility areas went from {_n(s.high_2010)} to {_n(s.high_2022)} "
           f"({_pct(s.high_change_pct)}), against {_pct(s.outside_change_pct)} outside them. The high-susceptibility "
           f"areas grew faster than the rest of the municipality in {int(s.municipalities_high_grew_faster)} "
           f"municipalities and lost people in {int(s.municipalities_high_declined)}.", "",
           f"Largest gains in high {proc} susceptibility areas in {case.state}:", ""]
    t = pd.DataFrame({"Municipality": top.nm_mun, "2010": top.pop_2010.map(_n), "2022": top.pop_2022.map(_n),
                      "Change": top.change.map(lambda v: f"{v:+,.0f}"), "Change (%)": top.change_pct.map(_pct),
                      "Rest of the municipality (%)": top.change_outside_pct.map(_pct)})
    out += [_md(t), ""]
    f = tables / f"{slug}_flood_2024.csv"
    if case.flood and f.exists():
        fl = pd.read_csv(f, encoding="utf-8")
        city = fl[fl.area == case.city].set_index("susceptibility_class")
        hi = city.loc["high"]
        out += [f"**The flood of May 2024.** Of the people living in {case.city}'s high flood susceptibility areas in "
                f"2022, {_n(hi.flooded)} ({hi.pct_of_class_flooded:.0f}%) were inside the flood extent of 6 May 2024; "
                f"they were {hi.pct_of_flooded:.0f}% of all the people the flood reached in the city. "
                f"{_n(city.loc['not classed'].flooded)} flooded people "
                f"({city.loc['not classed'].pct_of_flooded:.0f}%) lived outside any susceptibility class.", ""]
        t = pd.DataFrame({"Area": fl.area, "Susceptibility class": fl.susceptibility_class,
                          "People, 2022": fl.total.map(_n), "Flooded": fl.flooded.map(_n),
                          "Share of the class flooded (%)": fl.pct_of_class_flooded.map(lambda v: "–" if pd.isna(v) else f"{v:.1f}"),
                          "Share of the flooded (%)": fl.pct_of_flooded.map(lambda v: f"{v:.1f}")})
        out += [_md(t), ""]
    return "\n".join(out)


def write(out, path):
    tables = out / "tables" / "cases"
    parts = [INTRO] + [section(slug, tables) for slug in CASES if (tables / f"{slug}_municipality.csv").exists()]
    path.write_text("\n".join(parts).rstrip() + "\n", encoding="utf-8")
