"""Bonus: Dorling cartogram of 2023 remittances, circles sized by 2023 population. Run: python bonus_dorling.py
(Python has no standard Dorling function, so a short routine pushes overlapping circles apart.)"""
from common import *
from matplotlib.patches import Circle
from matplotlib.collections import PatchCollection

long, ctry = load_wb()
w = recode_and_join(load_world(), ctry)
wm = no_antarctica(w)

wdi = pd.read_csv(BASE + "wdi_multi.csv")
pop = wdi[wdi.year == 2023][["iso3", "pop"]]
d = wm.merge(pop, left_on="key", right_on="iso3", how="left")
d = d[d["pop"].notna()].copy()

pr = d.to_crs(EE)
cen = np.c_[pr.geometry.centroid.x, pr.geometry.centroid.y]
rad = np.sqrt(d["pop"].values); rad = rad / rad.max() * 1.3e6      # circle area proportional to population
pos = cen.copy()
for it in range(400):
    moved = 0
    for i in range(len(pos)):
        diff = pos[i] - pos; dist = np.hypot(diff[:, 0], diff[:, 1]); mind = rad[i] + rad
        ov = (dist < mind) & (np.arange(len(pos)) != i)
        if ov.any():
            vec = diff[ov] / np.maximum(dist[ov], 1)[:, None] * ((mind[ov] - dist[ov]) / 2)[:, None]
            pos[i] += vec.sum(0) * .5; moved += 1
    pos += (cen - pos) * 0.01                                         # pull back toward true position
    if moved == 0: break

vals = d.r23.values; vmax = np.nanpercentile(wm.r23, 98)
fig, ax = plt.subplots(figsize=(13, 7))
wm.to_crs(EE).plot(ax=ax, color="#eeeeee", edgecolor="white", linewidth=.2)
has = ~np.isnan(vals)
pc = PatchCollection([Circle(pos[i], rad[i]) for i in np.where(has)[0]], edgecolor="#555", linewidth=.2)
pc.set_array(vals[has]); pc.set_cmap(plt.cm.YlGnBu); pc.set_clim(0, vmax); ax.add_collection(pc)
ax.add_collection(PatchCollection([Circle(pos[i], rad[i]) for i in np.where(~has)[0]],
                                  facecolor="#c8c8c8", edgecolor="#555", linewidth=.2))
ax.autoscale_view(); ax.set_aspect("equal"); ax.set_axis_off()
plt.colorbar(pc, ax=ax, orientation="horizontal", shrink=.5, pad=.02, label="% of GDP (capped at 98th percentile)", extend="max")
ax.set_title("Dorling cartogram: remittances received, % of GDP, 2023 (circle area = population 2023)\n"
             "Source: World Bank WDI. Projection: Equal Earth (EPSG:8857); gray = no data", fontsize=10)
fig.savefig(f"{FIG}/bonus_dorling.svg", bbox_inches="tight"); plt.close()
print("saved figures/bonus_dorling.svg")
print("Largest circles (country, population, 2023 remit % GDP):",
      d.assign(r=vals).nlargest(5, "pop")[["ADMIN", "pop", "r"]].round(2).values.tolist())
