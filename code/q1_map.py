"""Q1: from the raw World Bank file to a world map (parts 1.1 to 1.5). Run: REG_N=42 python q1_map.py"""
from common import *

# 1.1 read, reshape, remove aggregates, check the metadata join
long, ctry = load_wb()
print("Rows not matched in metadata:", long[long._merge == "left_only"]["Country Code"].unique().tolist())
print("Economies remaining:", ctry["Country Code"].nunique())
v23 = ctry[(ctry.year == 2023) & ctry.remit.notna()]
print("Economies with a 2023 value:", len(v23))

# 1.2 join 2023 values to the map on three keys
world = load_world()
v = v23[["Country Code", "remit"]]
for k in ["ISO_A3", "ISO_A3_EH", "ADM0_A3"]:
    j = world.merge(v, left_on=k, right_on="Country Code", how="left")
    print(f"Map units with a value, key {k}:", int(j.remit.notna().sum()))

# 1.3 anti-joins with the best key (ISO_A3_EH), then recode Kosovo
best = "ISO_A3_EH"
print("Map units with no value:", len(world[~world[best].isin(v["Country Code"])]))
print("WB economies with a 2023 value but no map unit:", len(v23[~v23["Country Code"].isin(world[best])]))
w = recode_and_join(world, ctry, best)
print("Final map units with a value (after recoding Kosovo KOS -> XKX):", int(w.r23.notna().sum()))

# 1.4 focus country
fc = pd.read_csv(BASE + "countries.csv").iloc[((REG_N - 1) % 217)]
r = ctry[(ctry["Country Code"] == fc.iso3) & (ctry.year == 2023)].remit
val = None if r.empty or r.isna().all() else float(r.iloc[0])
row = w[w.key == fc.iso3]
print(f"Focus country k={((REG_N-1)%217)+1}: {fc.country} ({fc.iso3}); 2023 value = {val}; has map unit: {len(row) > 0}")

# 1.5 map, Equal Earth, no Antarctica, sequential palette
wm = no_antarctica(w)
title = ("Personal remittances received, % of GDP, 2023.\n"
         "Source: World Bank WDI (BX.TRF.PWKR.DT.GD.ZS). Projection: Equal Earth (EPSG:8857)")
fig, ax = plt.subplots(figsize=(11, 6))
choropleth(ax, wm, "r23", EE, title, "YlGnBu", None, 0, np.nanpercentile(wm.r23, 98),
           "% of GDP (color range capped at 98th percentile)")
fig.savefig(f"{FIG}/q1_map_equal_earth.svg", bbox_inches="tight"); plt.close()
print("saved figures/q1_map_equal_earth.svg")
