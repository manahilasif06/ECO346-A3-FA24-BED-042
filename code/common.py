"""Shared helpers for ECO346 A3: reading files from the course repo, building the joined map table, plotting.
Not run on its own; each question has its own script that imports this."""
import os, io, urllib.request
import numpy as np, pandas as pd, geopandas as gpd
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = "https://raw.githubusercontent.com/rafi-amiruddin/DVTE/main/data/"
RAW  = BASE + "external/wb_remittances_raw/API_BX.TRF.PWKR.DT.GD.ZS_DS2_en_csv_v2_11345.csv"
META = BASE + "external/wb_remittances_raw/Metadata_Country_API_BX.TRF.PWKR.DT.GD.ZS_DS2_en_csv_v2_11345.csv"
FIG  = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figures")
os.makedirs(FIG, exist_ok=True)
plt.rcParams["svg.fonttype"] = "none"
EE, WMERC = "EPSG:8857", "EPSG:3857"
REG_N = int(os.environ.get("REG_N", "42"))          # last three digits of registration number

def read_gpkg(url):
    """Download the GeoPackage from the repository URL into memory and read it."""
    with urllib.request.urlopen(url) as r:
        data = r.read()
    return gpd.read_file(io.BytesIO(data))

def load_wb():
    """Q1.1: read raw WB file, reshape to country-year, drop aggregates (no Region)."""
    raw = pd.read_csv(RAW, skiprows=4, encoding="utf-8-sig")
    raw = raw.loc[:, ~raw.columns.str.startswith("Unnamed")]
    meta = pd.read_csv(META, encoding="utf-8-sig")
    long = raw.drop(columns=["Indicator Name", "Indicator Code"]).melt(
        id_vars=["Country Name", "Country Code"], var_name="year", value_name="remit")
    long["year"] = long.year.astype(int)
    long = long.merge(meta[["Country Code", "Region", "IncomeGroup"]], on="Country Code", how="left", indicator=True)
    ctry = long[long.Region.notna()].copy()
    return long, ctry

def load_world():
    return read_gpkg(BASE + "geo/world_ne110.gpkg")

def recode_and_join(world, ctry, key="ISO_A3_EH"):
    """Best key + Kosovo recode; attaches 2023 (r23) and 2013 (r13) values."""
    world = world.copy()
    world["key"] = world[key]
    world.loc[world.ADM0_A3 == "KOS", "key"] = "XKX"
    for yr, col in [(2023, "r23"), (2013, "r13")]:
        v = ctry[ctry.year == yr][["Country Code", "remit"]].rename(columns={"remit": col})
        world = world.merge(v, left_on="key", right_on="Country Code", how="left").drop(columns="Country Code")
    world["chg"] = world.r23 - world.r13
    return world

def no_antarctica(w):
    return w[w.CONTINENT != "Antarctica"].copy()

def choropleth(ax, gdf, col, crs, title, cmap, norm=None, vmin=None, vmax=None, legend_label=""):
    """Choropleth with gray for no data, an explicit colorbar legend and a title."""
    g = gdf.to_crs(crs)
    nd, hd = g[g[col].isna()], g[g[col].notna()]
    if norm is None:
        norm = matplotlib.colors.Normalize(vmin=vmin, vmax=vmax)
    nd.plot(ax=ax, color="#c8c8c8", edgecolor="white", linewidth=.3)
    hd.plot(ax=ax, column=col, cmap=cmap, norm=norm, edgecolor="white", linewidth=.3)
    sm = plt.cm.ScalarMappable(norm=norm, cmap=cmap)
    ext = "max" if (norm.vmax is not None and np.nanmax(hd[col]) > norm.vmax) else "neither"
    plt.colorbar(sm, ax=ax, orientation="horizontal", shrink=.6, pad=.02, label=legend_label, extend=ext)
    ax.set_axis_off(); ax.set_title(title, fontsize=10)
    ax.text(0.01, 0.02, "Gray = no data", transform=ax.transAxes, fontsize=8, color="#555")
