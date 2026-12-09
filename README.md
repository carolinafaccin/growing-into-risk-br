# GROWING-INTO-RISK-BRAZIL

**Did Brazilian cities grow into the areas most susceptible to floods and landslides?** A reproducible analysis of how many people lived in the high-susceptibility areas of the Brazilian Geological Survey (SGB) maps in the 2010 and 2022 censuses, in every municipality with a map.

The SGB has mapped flood and landslide susceptibility in 839 municipalities. This repository crosses those maps with the census population placed on census addresses, for 2010 and 2022, and asks whether the population inside the high-susceptibility areas grew faster or slower than in the rest of the same municipality.

## Key results

- **Overall, no.** In the 833 municipalities with a flood map, 11.3 million people lived in high-susceptibility areas in 2010 and 11.6 million in 2022: +3.1%, against +7.0% in the rest of the same municipalities. For landslides (839 municipalities) the population in high areas fell from 1.30 to 1.27 million (−2.4%), while the rest grew 6.8%.
- **But a large minority did.** In 204 municipalities the population in high flood areas grew faster than in the rest of the municipality, and in 203 for landslides; in 476 and 396 it declined.
- **Where it grew most, in people:** for floods, Itajaí (+59 thousand), Paulista (+37 thousand), Florianópolis (+37 thousand), São Paulo (+33 thousand) and Palhoça (+32 thousand); for landslides, Manaus (+19 thousand, +65% against +14% in the rest of the city), São Paulo (+14 thousand) and Florianópolis (+5 thousand).
- **Santa Catarina stands out:** it is the only state where the population in high flood areas grew more than 30%, faster than its already fast-growing municipalities. In most other states it grew slower than the rest or declined.
- **Floods reach far more people than landslides.** About 10% of the population of the mapped municipalities lives in high flood susceptibility areas, against 1.3% in high landslide areas. Rio de Janeiro (940 thousand) and Recife (830 thousand) lead for floods, Salvador (111 thousand) for landslides.

## Figures

![Two maps of Brazil, flood and landslide, with a circle for each mapped municipality sized by the people in high-susceptibility areas in 2022 and colored by whether that population grew faster than the rest of the municipality, grew slower, or declined. Most circles are on the coast from Pernambuco to Rio Grande do Sul; the declines dominate, with clusters of faster growth in São Paulo, Rio de Janeiro and Santa Catarina](docs/img/map_change.png)

![Dot plot by state of the population change from 2010 to 2022 inside the high-susceptibility areas and in the rest of the municipality, for floods and for landslides. In almost every state the inside dot is to the left of the outside dot; the exceptions for floods are Amazonas, Amapá, Roraima, Pernambuco, Rio de Janeiro, Santa Catarina and the Federal District](docs/img/inside_outside.png)

![Dumbbell chart of the ten municipalities with the most people in high-susceptibility areas in 2022, with 2010 and 2022 values. Floods: Rio de Janeiro, Recife, Porto Alegre, Duque de Caxias, Fortaleza, Campos dos Goytacazes, São Paulo, Belém, Santos and Jaboatão dos Guararapes. Landslides: Salvador, São Paulo, Rio de Janeiro, Juiz de Fora, Belo Horizonte, Manaus, Nova Friburgo, Blumenau, Petrópolis and Recife; Manaus grew 65%](docs/img/top_municipalities.png)

## How it works

```mermaid
flowchart LR
    A["SGB susceptibility maps<br/>839 municipalities, harmonized"] --> D
    B["Population points 2010 and 2022<br/>census population on census addresses"] --> D
    C["IBGE municipal boundaries 2024"] --> D
    D["pipeline.py"] --> E["tables (CSV)"]
    D --> F["figures (PNG)"]
```

1. **Susceptibility.** The SGB municipal susceptibility maps, harmonized into one national base (Faccin, 2026, [cartas-suscetibilidade-sgb](https://github.com/carolinafaccin/cartas-suscetibilidade-sgb)). Only the two processes mapped with ordinal classes (high, medium, low) everywhere are used: **flood** (833 municipalities; one more mixes classed and unclassed sheets and is left out) and **landslide** (*movimento de massa*, 839). "High susceptibility" is the high class of each map. Flash floods and debris flows are mapped only as susceptible or not and are left out.
2. **Population.** The census population of each census tract placed on its addresses (CNEFE), for 2010 and 2022: the points behind the [BrazilPop](https://doi.org/10.5281/zenodo.22918300) grids (Possantti & Faccin, 2026). Each point carries the number of residents it stands for.
3. **Overlay.** Municipality by municipality, the points inside the municipal boundary (IBGE 2024, the same boundary for both years) are summed, and so are the points inside the high-susceptibility polygons of each process. A point inside two overlapping polygons of the same process counts once.
4. **Comparison.** For each municipality and process: population inside high-susceptibility areas in 2010 and 2022, its change, and the change in the rest of the municipality.

### Caveats

- **Susceptibility is not risk.** The maps show where the terrain is prone to a process, not where disasters happened or where people are exposed to a given hazard level. For risk areas, see the SGB risk sectorization.
- **One map, two dates.** Each municipality has one map, published between 2006 and 2026 (most from 2014 on). The same polygons are used for 2010 and 2022.
- **Placement precision differs between censuses.** In 2022 the population is placed on each address; in 2010 the address coordinates are coarser (often on the block face), so the 2010 count near the edge of a polygon is less precise. Changes in small areas, with a few hundred people, should be read with care.
- **Municipal totals** come from the points inside the 2024 boundary and may differ slightly from the published census totals of the municipality.

## Run it

```bash
python -m venv venv && source venv/bin/activate
pip install -r requirements.txt
cp config/config.local.json.example config/config.local.json   # set the three folders
python pipeline.py                     # tables + figures + README images
python pipeline.py --only tables --uf RS SC   # recompute some states
python pipeline.py --only figures      # redraw the figures
pytest
```

`config/config.local.json` (gitignored) sets three folders:

| Key | Purpose |
|---|---|
| `sources_dir` | Shared raw-data catalog. Reads the harmonized SGB base from `faccin_zenodo/cartas-suscetibilidade-sgb/` (the files of the Zenodo record: `suscetibilidade_<tema>_<UF>.parquet`, `municipios.csv` and `malha_municipal_ibge_2024.parquet`) |
| `outputs_dir` | Outputs go to `outputs_dir/growing-into-risk-brazil/`: `tables/` and `figures/` |
| `population_dir` | Population points, one folder per census year: `<year>/pontos_uf=<IBGE state code>.parquet` with `lon`, `lat` (SIRGAS 2000) and `w_pes` (residents) |

The population points are not distributed with this repository; the BrazilPop grids built from them are on Zenodo. Only aggregated results, by municipality, are published here.

## Outputs (`outputs_dir/growing-into-risk-brazil`)

| File | Content |
|---|---|
| `tables/population_high_susceptibility.csv` | One row per municipality and process: population inside high-susceptibility areas in 2010 and 2022 (`pop_2010`, `pop_2022`), change, municipal population, change outside high-susceptibility areas and share of the municipal population inside them |
| `tables/population_long.csv` | The same counts in long format (`cd_mun`, `year`, `process`, `population`; `total` = whole municipality) |
| `tables/summary.csv` | Totals for all mapped municipalities, by process |
| `tables/growth_by_state.csv` | Growth inside and outside high-susceptibility areas, by state |
| `figures/*.png` | The figures above |

## Data and credits

- **Susceptibility maps:** Serviço Geológico do Brasil (SGB/CPRM), municipal susceptibility maps to gravitational mass movements and floods. Each map has its own authors, listed with the recommended citation in `cartas.csv` of the harmonized base.
- **Harmonized base:** Faccin, C. R. (2026). Cartas municipais de suscetibilidade do SGB harmonizadas para o Brasil. Zenodo. [doi:10.5281/zenodo.23417168](https://doi.org/10.5281/zenodo.23417168) (data restricted for now; the code is open at [cartas-suscetibilidade-sgb](https://github.com/carolinafaccin/cartas-suscetibilidade-sgb)).
- **Population:** IBGE, 2010 and 2022 censuses and the national address register (CNEFE); BrazilPop (Possantti & Faccin, 2026), [doi:10.5281/zenodo.22918300](https://doi.org/10.5281/zenodo.22918300).
- **Boundaries:** IBGE, municipal boundaries 2024.

## License

Code under the [GNU General Public License v3.0](LICENSE). The bundled Source Code Pro fonts are under the SIL Open Font License (`assets/fonts/OFL.txt`).
