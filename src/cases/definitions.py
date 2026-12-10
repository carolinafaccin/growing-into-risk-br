"""The four case studies: a state and one of its municipalities, with the process looked at and the map settings."""
from dataclasses import dataclass


@dataclass
class Case:
    slug: str
    uf: str
    state: str
    cd_mun: str
    city: str
    process: str              # inundacao or movimento_massa
    hex_m: float = 400        # hexagon circumradius, metres
    zoom: str = "municipality"  # "municipality" or "urban": the map frames the populated part of the municipality
    locator: str = "upper left"  # corner of the locator map, when zoom="urban"
    flood: bool = False       # cross with the observed May 2024 flood extent
    title: str = ""


CASES = {c.slug: c for c in [
    Case("sc_itajai", "SC", "Santa Catarina", "4208203", "Itajaí", "inundacao", hex_m=350,
         title="Itajaí: a city growing on its floodplain"),
    Case("rs_porto_alegre", "RS", "Rio Grande do Sul", "4314902", "Porto Alegre", "inundacao", hex_m=400,
         flood=True, title="Porto Alegre: the flood map and the May 2024 flood"),
    Case("rj_petropolis", "RJ", "Rio de Janeiro", "3303906", "Petrópolis", "movimento_massa", hex_m=300,
         zoom="urban", title="Petrópolis: holding on to the slopes"),
    Case("am_manaus", "AM", "Amazonas", "1302603", "Manaus", "movimento_massa", hex_m=400, zoom="urban",
         locator="lower left",
         title="Manaus: new neighborhoods on landslide-prone ground"),
]}
