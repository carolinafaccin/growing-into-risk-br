"""growing-into-risk-br: SGB susceptibility maps + population points -> tables and figures.

    python pipeline.py                     # everything
    python pipeline.py --only tables       # population in high-susceptibility areas, by municipality
    python pipeline.py --only figures      # redraw the figures from the tables
    python pipeline.py --uf RS SC          # only some states (tables)
    python pipeline.py --only cases        # the four case studies: tables, maps and docs/cases.md
    python pipeline.py --only cases --case am_manaus   # one case (the report keeps the others' text)

Inputs come from sources_dir and outputs_dir, set in config/config.local.json; outputs go to
outputs_dir/growing-into-risk-br. The README figures are copied to docs/img.
"""
import argparse
import shutil
import sys
import time
from pathlib import Path

import geopandas as gpd
import pandas as pd

sys.path.insert(0, str(Path(__file__).parent))

from src import config  # noqa: E402
from src.analysis import exposure  # noqa: E402
from src.analysis.summary import summary  # noqa: E402
from src.cases import report  # noqa: E402
from src.cases.definitions import CASES  # noqa: E402
from src.cases.run import run as run_cases  # noqa: E402
from src.figures import national, style  # noqa: E402

README_FIGURES = ["map_change", "top_municipalities", "inside_outside"]


def run_tables(sgb, pop, out, ufs):
    municipalities = pd.read_csv(sgb / "municipios.csv", dtype=str, encoding="utf-8")
    boundaries = gpd.read_parquet(sgb / "malha_municipal_ibge_2024.parquet")
    boundaries = boundaries[boundaries.cd_mun.isin(municipalities.cd_mun)][["cd_mun", "geometry"]].to_crs(4674)
    ufs = ufs or sorted(municipalities.sigla_uf.unique())
    parts = []
    for uf in ufs:
        t = time.time()
        parts.append(exposure.state(sgb, pop, uf, municipalities, boundaries))
        print(f"{uf}: {len(parts[-1])} rows ({time.time() - t:.0f} s)")
    long = pd.concat(parts, ignore_index=True)
    f = out / "tables" / "population_long.csv"
    if f.exists() and len(ufs) < municipalities.sigla_uf.nunique():  # partial run: keep the other states
        old = pd.read_csv(f, dtype={"cd_mun": str})
        old = old[~old.cd_mun.isin(municipalities.cd_mun[municipalities.sigla_uf.isin(ufs)])]
        long = pd.concat([old, long], ignore_index=True)
    long.round(3).to_csv(f, index=False, encoding="utf-8")
    w = exposure.wide(long, municipalities)
    w.round(3).to_csv(out / "tables" / "population_high_susceptibility.csv", index=False, encoding="utf-8")
    summary(w).to_csv(out / "tables" / "summary.csv", index=False, encoding="utf-8")
    print(summary(w).to_string(index=False))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--only", nargs="+", choices=["tables", "figures", "cases"], help="run only these steps")
    ap.add_argument("--uf", nargs="+", help="states to (re)compute in the tables step")
    ap.add_argument("--case", nargs="+", choices=list(CASES), help="cases to (re)compute in the cases step")
    a = ap.parse_args()
    steps = a.only or ["tables", "figures", "cases"]
    sgb, pop, out = config.load()
    if "tables" in steps:
        run_tables(sgb, pop, out, [u.upper() for u in a.uf] if a.uf else None)
    if "figures" in steps:
        national.draw_all(sgb, out)
        img = Path(__file__).parent / "docs" / "img"
        img.mkdir(parents=True, exist_ok=True)
        for name in README_FIGURES:
            shutil.copy(out / "figures" / f"{name}.png", img / f"{name}.png")
    if "cases" in steps:
        style.setup()
        results = run_cases(sgb, config.sources_dir(), pop, out, a.case)
        img = Path(__file__).parent / "docs" / "img"
        img.mkdir(parents=True, exist_ok=True)
        for slug in results:
            shutil.copy(out / "figures" / f"case_{slug}.png", img / f"case_{slug}.png")
        report.write(out, Path(__file__).parent / "docs" / "cases.md")


if __name__ == "__main__":
    main()
