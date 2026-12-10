"""Paths, read from config/config.local.json (gitignored), like the other repositories.

- sources_dir      shared raw-data catalog: the harmonized SGB susceptibility maps
- outputs_dir      shared outputs: this project's outputs go to outputs_dir/growing-into-risk-br
- population_dir   population points, one folder per census year (<year>/points_uf=<IBGE state code>.parquet,
                   columns lon, lat, w_people; SIRGAS 2000): the census population placed on the census addresses
"""
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

# processes mapped with ordinal classes (high, medium, low) in the SGB maps
PROCESSES = {"inundacao": "flood", "movimento_massa": "landslide"}
THEME = {"inundacao": "inundacao", "movimento_massa": "massa"}
HIGH = 4  # classe_num: 4 high, 3 medium, 2 low
YEARS = (2010, 2022)

# IBGE state codes, as in the population point file names
UF_CODES = {"RO": 11, "AC": 12, "AM": 13, "RR": 14, "PA": 15, "AP": 16, "TO": 17, "MA": 21, "PI": 22, "CE": 23,
            "RN": 24, "PB": 25, "PE": 26, "AL": 27, "SE": 28, "BA": 29, "MG": 31, "ES": 32, "RJ": 33, "SP": 35,
            "PR": 41, "SC": 42, "RS": 43, "MS": 50, "MT": 51, "GO": 52, "DF": 53}


def _utf8_console():
    for s in (sys.stdout, sys.stderr):
        if s.encoding and s.encoding.lower() not in ("utf-8", "utf8"):
            s.reconfigure(encoding="utf-8")


def sources_dir():
    """The shared raw-data catalog (sources_dir in config/config.local.json)."""
    cfg = json.loads((ROOT / "config" / "config.local.json").read_text(encoding="utf-8"))
    return Path(cfg["sources_dir"])


def load():
    """Return (sgb_dir, pop_dir, out_dir) and create the output folders."""
    _utf8_console()
    cfg_path = ROOT / "config" / "config.local.json"
    if not cfg_path.exists():
        raise SystemExit(f"Missing {cfg_path.name}: copy config/config.local.json.example and set the three folders.")
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    sources_dir, outputs_dir = Path(cfg["sources_dir"]), Path(cfg["outputs_dir"])
    sgb = sources_dir / "faccin_zenodo" / "cartas-suscetibilidade-sgb"
    pop = Path(cfg["population_dir"])
    out = outputs_dir / "growing-into-risk-br"
    for sub in ("tables", "figures"):
        (out / sub).mkdir(parents=True, exist_ok=True)
    return sgb, pop, out
