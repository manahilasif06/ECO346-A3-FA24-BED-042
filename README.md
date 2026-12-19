# ECO346 Assignment 3 (Section B): Remittances across the world

Registration number FA24-BED-042, so N = 42 and k = ((42 - 1) mod 217) + 1 = 42.
Focus country (row 42 of `countries.csv`): **Colombia (COL)**.

Language: Python (geopandas, matplotlib). Install: `pip install pandas geopandas matplotlib`.

## Code files (one per part, all in `code/`)

| File | What it does | Writes |
|---|---|---|
| `common.py` | shared helpers: reads files from the repo URL, joins, Kosovo recode, choropleth function | none (imported) |
| `q1_map.py` | Q1.1 to Q1.5: read and reshape, three joins, anti-joins, recode, focus country, map | `figures/q1_map_equal_earth.svg` |
| `q2_projections.py` | Q2.1 and Q2.2: continent area shares in two projections, side-by-side map | `figures/q2_mercator_vs_equal_earth.svg` |
| `q3_change.py` | Q3.1 and Q3.2: 2013 to 2023 change, diverging map | `figures/q3_change_map.svg` |
| `bonus_dorling.py` | Bonus: Dorling cartogram | `figures/bonus_dorling.svg` |

Run each from the `code/` folder, for example `REG_N=42 python q1_map.py`. Each script prints the numbers reported below.
Every file is read from `https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/`; no local copies.

## Question 1: From a raw World Bank file to a world map

**1.1 Reading, reshaping, removing aggregates.** The raw file has 266 rows. After skipping the four note lines
and melting the year columns, each row is a country-year. Joining to the metadata file on the country code
matched 265 of 266 rows; the unmatched row is "Not classified" (INX), which is not an economy. Rows with no Region
are aggregates and are dropped.
- Economies remaining: **217**
- Economies with a 2023 value: **174**

**1.2 Three join keys** (2023 values joined to the 177 map units):

| Key | Map units with a value |
|---|---|
| ISO_A3 | 141 |
| ISO_A3_EH | 143 |
| ADM0_A3 | 142 |

**1.3 Anti-joins and recode.** Best key: ISO_A3_EH (143). Anti-joins on that key: 34 map units have no value, and
31 World Bank economies with a 2023 value have no map unit. The map unit recovered by recoding is **Kosovo**: the map
has -99 in ISO_A3_EH and KOS in ADM0_A3, while the World Bank uses XKX. After setting its key to XKX,
**144 map units** have a value.

*Why ISO_A3 misses two large countries, and why many units still have no value.* ISO_A3 holds -99 for France and Norway, so they cannot match the World Bank's FRA and NOR, while ISO_A3_EH carries their real codes. Many map units still have no value for two reasons. The World Bank reports no 2023 figure for 43 economies, such as Iran, Afghanistan and Cuba. And some map units are not World Bank economies at all, for example Taiwan, Antarctica and Somaliland.

**1.4 Focus country: Colombia.** 2023 value: **2.76% of GDP** (2.756). It has a map unit after the join (key COL
matches directly).

**1.5 Map.** `figures/q1_map_equal_earth.svg`: Equal Earth (EPSG:8857), Antarctica excluded, sequential YlGnBu palette,
color range capped at the 98th percentile (about 26% of GDP) so that a few extreme values do not wash out the rest,
gray = no data.

![Q1 map: remittances 2023, Equal Earth](figures/q1_map_equal_earth.svg)

## Question 2: Projections change what a map says

**2.1 Share of total area by continent (Antarctica excluded), %:**

| Continent | Web Mercator (EPSG:3857) | Equal Earth (EPSG:8857) |
|---|---|---|
| Africa | 10.2 | 22.2 |
| Asia | 14.4 | 23.1 |
| Europe | 31.1 | 17.1 |
| North America | 34.6 | 18.1 |
| Oceania | 3.3 | 6.3 |
| South America | 6.4 | 13.2 |
| Seven seas (open ocean) | 0.0 | 0.0 |

**2.2 Side by side:** `figures/q2_mercator_vs_equal_earth.svg`.

![Q2: Web Mercator beside Equal Earth](figures/q2_mercator_vs_equal_earth.svg)

**2.3 Which projection for a choropleth.** A choropleth should use an equal-area projection such as Equal Earth, because readers judge a map by how much of the page each color covers. In Web Mercator, Africa takes only 10.2% of the map against its true 22.2%, while Europe is inflated from 17.1% to 31.1%. An African country would therefore look less important than a European one of the same real size. Equal Earth keeps areas proportional, so the amount of color matches the amount of land.

## Question 3: Mapping change

**3.1** Change = 2023 value minus 2013 value, in percentage points (pp) of GDP.
- Economies with both years: 167; **countries on the map with a change: 141**
- Falls among those on the map: **57** (rises: 84)
- Largest rise: **Nicaragua, +16.34 pp**
- Largest fall: **Armenia, -13.32 pp**
- Focus country, Colombia: **+1.59 pp** (1.16 in 2013 to 2.76 in 2023)

**3.2 Map:** `figures/q3_change_map.svg`, diverging RdBu with the midpoint at 0 and a symmetric range of -17 to +17 pp.

![Q3: change in remittances 2013 to 2023](figures/q3_change_map.svg)

**3.3 Why the midpoint is zero.** Zero means no change, so the neutral color must sit there: the hue then shows the direction and the darkness shows the size. If one side of the scale were longer, a rise of 10 and a fall of 10 would get different shades, and the neutral color would drift to a value that is not zero. Small rises or falls could then look like "no change", and readers would misjudge both direction and size.

## Bonus: Dorling cartogram
`figures/bonus_dorling.svg`: each country is a circle with area proportional to its 2023 population, colored by 2023
remittances (% of GDP).

![Bonus: Dorling cartogram](figures/bonus_dorling.svg)

The Question 1 map gives the most space to Russia, Canada and Australia, where remittances are tiny, because land area sets the amount of ink. The Dorling cartogram sizes each country by its population, so it shows how many people live in low- or high-remittance countries. India and Pakistan become large, and small heavily dependent places such as Tonga and Samoa stay visible instead of vanishing.
