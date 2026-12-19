"""Q2: projections change what a map says (parts 2.1 and 2.2). Run: python q2_projections.py"""
from common import *

long, ctry = load_wb()
w = recode_and_join(load_world(), ctry)
wm = no_antarctica(w)

# 2.1 continent shares of total area (Antarctica excluded) in both projections
def shares(crs):
    a = wm.to_crs(crs).geometry.area
    return a.groupby(wm.CONTINENT).sum() / a.sum() * 100
tab = pd.DataFrame({"Web Mercator (EPSG:3857) %": shares(WMERC),
                    "Equal Earth (EPSG:8857) %": shares(EE)}).round(1)
pd.set_option("display.width", 120)
print(tab)

# 2.2 Question 1 map in Web Mercator beside Equal Earth
vmax = np.nanpercentile(wm.r23, 98)
fig, axs = plt.subplots(1, 2, figsize=(16, 5.5))
choropleth(axs[0], wm, "r23", WMERC, "Remittances, % of GDP, 2023 (World Bank WDI)\nProjection: Web Mercator (EPSG:3857)",
           "YlGnBu", None, 0, vmax, "% of GDP")
choropleth(axs[1], wm, "r23", EE, "Remittances, % of GDP, 2023 (World Bank WDI)\nProjection: Equal Earth (EPSG:8857)",
           "YlGnBu", None, 0, vmax, "% of GDP")
fig.savefig(f"{FIG}/q2_mercator_vs_equal_earth.svg", bbox_inches="tight"); plt.close()
print("saved figures/q2_mercator_vs_equal_earth.svg")
