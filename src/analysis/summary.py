"""Totals of the municipal table: for all mapped municipalities and by state."""
import pandas as pd


def summary(w):
    """National totals by process."""
    rows = []
    for p, g in w.groupby("process"):
        g = g.dropna(subset=["mun_pop_2010", "mun_pop_2022"])
        h10, h22, m10, m22 = g.pop_2010.sum(), g.pop_2022.sum(), g.mun_pop_2010.sum(), g.mun_pop_2022.sum()
        faster = (g.change_pct > g.change_outside_pct).sum()
        rows.append({"process": p, "municipalities": len(g), "high_2010": round(h10), "high_2022": round(h22),
                     "high_change_pct": round((h22 / h10 - 1) * 100, 1),
                     "outside_change_pct": round(((m22 - h22) / (m10 - h10) - 1) * 100, 1),
                     "municipalities_high_grew_faster": int(faster)})
    return pd.DataFrame(rows)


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
