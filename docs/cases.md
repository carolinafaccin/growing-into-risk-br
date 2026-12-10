# Case studies

Four places where the national table points to something worth a closer look: one state and one municipality each,
with a map of the municipality. A *high-susceptibility area* is the part of a municipality that the SGB map
classifies as high susceptibility to the process in question (flooding, or landslides and other mass movements).
The maps show the change in population between 2010 and 2022 on a hexagon grid, with the high-susceptibility areas
hatched over it and the water bodies filled. Where a map frames only the built-up part of the municipality, a
locator map in a corner shows the whole municipality and the area shown.

The tables and the hexagon grids are in `outputs_dir/growing-into-risk-br/tables/cases` after a run of
`python pipeline.py --only cases`; the figures, in `docs/img`.

## Santa Catarina and Itajaí

Santa Catarina is the only state where the population in high flood susceptibility areas grew by more than 30%. Itajaí, at the mouth of the Itajaí-Açu, added more people to them than any other mapped municipality in Brazil: most of the city lies on the floodplain, so growth there is growth in the high-susceptibility area.

![Itajaí: a city growing on its floodplain](img/case_sc_itajai.png)

**Itajaí.** People in high flood susceptibility areas went from 142,549 in 2010 to 201,340 in 2022 (+41.2%), against +53.9% in the rest of the municipality. In 2022, 76.2% of the municipality's population lived in them.

**Santa Catarina.** In the 151 municipalities of the state with a flood map, people in high-susceptibility areas went from 1,044,140 to 1,385,135 (+32.7%), against +22.9% outside them. The high-susceptibility areas grew faster than the rest of the municipality in 43 municipalities and lost people in 58.

Largest gains in high flood susceptibility areas in Santa Catarina:

| Municipality | 2010 | 2022 | Change | Change (%) | Rest of the municipality (%) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Itajaí | 142,549 | 201,340 | +58,792 | +41.2% | +53.9% |
| Florianópolis | 74,285 | 110,853 | +36,568 | +49.2% | +22.9% |
| Palhoça | 63,066 | 95,500 | +32,434 | +51.4% | +71.1% |
| Camboriú | 26,654 | 51,977 | +25,324 | +95.0% | +43.4% |
| Itapema | 34,646 | 57,752 | +23,106 | +66.7% | +63.7% |

## Rio Grande do Sul and Porto Alegre

Porto Alegre lost population between the censuses, in the high flood susceptibility areas too. The flood of May 2024 tests the map: the second panel and the last table cross the 2022 population with the flood extent observed on 6 May 2024 (Possantti et al., 2024).

![Porto Alegre: the flood map and the May 2024 flood](img/case_rs_porto_alegre.png)

**Porto Alegre.** People in high flood susceptibility areas went from 404,766 in 2010 to 385,364 in 2022 (-4.8%), against -5.6% in the rest of the municipality. In 2022, 28.9% of the municipality's population lived in them.

**Rio Grande do Sul.** In the 26 municipalities of the state with a flood map, people in high-susceptibility areas went from 794,886 to 755,794 (-4.9%), against +2.3% outside them. The high-susceptibility areas grew faster than the rest of the municipality in 5 municipalities and lost people in 18.

Largest gains in high flood susceptibility areas in Rio Grande do Sul:

| Municipality | 2010 | 2022 | Change | Change (%) | Rest of the municipality (%) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Eldorado do Sul | 28,365 | 32,184 | +3,819 | +13.5% | +22.6% |
| Torres | 17,786 | 18,872 | +1,086 | +6.1% | +35.0% |
| São Lourenço do Sul | 6,000 | 6,577 | +578 | +9.6% | -4.6% |
| Bento Gonçalves | 73 | 115 | +41 | +56.2% | +17.7% |
| Viamão | 64 | 69 | +5 | +8.4% | -6.4% |

**The flood of May 2024.** Of the people living in Porto Alegre's high flood susceptibility areas in 2022, 101,027 (26%) were inside the flood extent of 6 May 2024; they were 87% of all the people the flood reached in the city. 9,725 flooded people (8%) lived outside any susceptibility class.

| Area | Susceptibility class | People, 2022 | Flooded | Share of the class flooded (%) | Share of the flooded (%) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Porto Alegre | high | 385,364 | 101,027 | 26.2 | 87.4 |
| Porto Alegre | medium | 23,543 | 4,839 | 20.6 | 4.2 |
| Porto Alegre | low | 2,551 | 14 | 0.5 | 0.0 |
| Porto Alegre | not classed | 921,407 | 9,725 | 1.1 | 8.4 |
| 16 mapped municipalities of RS reached by the flood | high | 728,162 | 306,774 | 42.1 | 78.4 |
| 16 mapped municipalities of RS reached by the flood | medium | 154,225 | 47,026 | 30.5 | 12.0 |
| 16 mapped municipalities of RS reached by the flood | low | 134,647 | 11,934 | 8.9 | 3.0 |
| 16 mapped municipalities of RS reached by the flood | not classed | 2,806,916 | 25,534 | 0.9 | 6.5 |

## Rio de Janeiro and Petrópolis

Petrópolis lost population between 2010 and 2022, after the landslides of 2011 and before those of 2022, but not in its high landslide susceptibility areas.

![Petrópolis: holding on to the slopes](img/case_rj_petropolis.png)

**Petrópolis.** People in high landslide susceptibility areas went from 35,795 in 2010 to 36,680 in 2022 (+2.5%), against -6.8% in the rest of the municipality. In 2022, 13.2% of the municipality's population lived in them.

**Rio de Janeiro.** In the 92 municipalities of the state with a landslide map, people in high-susceptibility areas went from 254,331 to 243,299 (-4.3%), against +0.5% outside them. The high-susceptibility areas grew faster than the rest of the municipality in 31 municipalities and lost people in 47.

Largest gains in high landslide susceptibility areas in Rio de Janeiro:

| Municipality | 2010 | 2022 | Change | Change (%) | Rest of the municipality (%) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Niterói | 8,368 | 9,470 | +1,102 | +13.2% | -1.5% |
| Petrópolis | 35,795 | 36,680 | +885 | +2.5% | -6.8% |
| Três Rios | 5,156 | 5,642 | +486 | +9.4% | +1.8% |
| São José do Vale do Rio Preto | 2,051 | 2,372 | +321 | +15.6% | +8.4% |
| São Gonçalo | 898 | 1,202 | +304 | +33.8% | -10.3% |

## Amazonas and Manaus

Manaus has a small share of its people in high landslide susceptibility areas, but that share is growing much faster than the rest of the city.

![Manaus: new neighborhoods on landslide-prone ground](img/case_am_manaus.png)

**Manaus.** People in high landslide susceptibility areas went from 29,901 in 2010 to 49,378 in 2022 (+65.1%), against +13.6% in the rest of the municipality. In 2022, 2.4% of the municipality's population lived in them.

**Amazonas.** In the 4 municipalities of the state with a landslide map, people in high-susceptibility areas went from 30,294 to 49,850 (+64.6%), against +14.7% outside them. The high-susceptibility areas grew faster than the rest of the municipality in 2 municipalities and lost people in 1.

Largest gains in high landslide susceptibility areas in Amazonas:

| Municipality | 2010 | 2022 | Change | Change (%) | Rest of the municipality (%) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Manaus | 29,901 | 49,378 | +19,477 | +65.1% | +13.6% |
| Manacapuru | 331 | 410 | +79 | +24.0% | +18.6% |
| Tefé | 0 | 0 | +0 | – | +18.9% |
| Iranduba | 63 | 63 | -0 | -0.1% | +48.0% |
