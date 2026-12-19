"""Q3: mapping change 2013 to 2023 (parts 3.1 and 3.2). Run: REG_N=42 python q3_change.py"""
from common import *
from matplotlib.colors import TwoSlopeNorm

long, ctry = load_wb()
w = recode_and_join(load_world(), ctry)

# 3.1 change in percentage points of GDP (2023 minus 2013)
both = ctry.pivot(index="Country Code", columns="year", values="remit")[[2013, 2023]].dropna()
both["chg"] = both[2023] - both[2013]
names = ctry.drop_duplicates("Country Code").set_index("Country Code")["Country Name"]
mp = w[w.chg.notna()]
print("Economies with both years:", len(both))
print("Countries on the map with a change:", len(mp))
print("Falls on the map:", int((mp.chg < 0).sum()), "| rises:", int((mp.chg > 0).sum()))
print("Largest rises (map):", mp.nlargest(3, "chg")[["ADMIN", "chg"]].round(2).values.tolist())
print("Largest falls (map):", mp.nsmallest(3, "chg")[["ADMIN", "chg"]].round(2).values.tolist())
fc = pd.read_csv(BASE + "countries.csv").iloc[((REG_N - 1) % 217)]
print(f"Focus country {fc.country} ({fc.iso3}): change =",
      round(float(both.loc[fc.iso3, "chg"]), 2) if fc.iso3 in both.index else "no change can be computed")

# 3.2 diverging map, midpoint 0, equal side lengths
lim = float(np.ceil(mp.chg.abs().max()))
norm = TwoSlopeNorm(vcenter=0, vmin=-lim, vmax=lim)
fig, ax = plt.subplots(figsize=(11, 6))
choropleth(ax, no_antarctica(w), "chg", EE,
           "Change in remittances received, 2013 to 2023 (percentage points of GDP)\n"
           "Source: World Bank WDI. Projection: Equal Earth (EPSG:8857)",
           "RdBu_r", norm, legend_label="pp of GDP (2023 minus 2013); red = rise, blue = fall")
fig.savefig(f"{FIG}/q3_change_map.svg", bbox_inches="tight"); plt.close()
print(f"saved figures/q3_change_map.svg (scale -{lim:.0f} to +{lim:.0f}, midpoint 0)")
