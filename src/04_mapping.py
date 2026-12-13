"""
04_mapping.py - Cartographie du risque relatif de mortalite infantile (modele BYM) par
region de Cote d'Ivoire, avec indication des regions a exces de risque significatif.

Sortie : reports/maps/bym_risk_map.png
"""
import os
import geopandas as gpd
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.colors as mcolors

BASE = os.path.join(os.path.dirname(__file__), "..")
REPORT_DIR = os.path.join(BASE, "reports")
MAP_DIR = os.path.join(REPORT_DIR, "maps")
os.makedirs(MAP_DIR, exist_ok=True)

GADM_PATH = r"C:\Users\ASUS\demographic-ml-africa\data\raw\gadm_civ1\gadm41_CIV_1.json"


def run():
    results = pd.read_csv(os.path.join(REPORT_DIR, "bym_results.csv"))
    gdf = gpd.read_file(GADM_PATH)
    gdf = gdf.merge(results, left_on="NAME_1", right_on="region_nom", how="left")

    fig, ax = plt.subplots(figsize=(14, 14))
    cmap = plt.cm.RdYlGn_r
    norm = mcolors.TwoSlopeNorm(vmin=gdf["risque_relatif_bym"].min(), vcenter=1.0,
                                 vmax=gdf["risque_relatif_bym"].max())
    gdf.plot(column="risque_relatif_bym", cmap=cmap, norm=norm, ax=ax,
              edgecolor="black", linewidth=0.8, legend=True,
              legend_kwds={"label": "Risque relatif de mortalite infantile (BYM)", "shrink": 0.6})

    centroids = gdf.geometry.representative_point()
    for i, row in gdf.iterrows():
        label = f"{row['NAME_1']}\nRR={row['risque_relatif_bym']:.2f}"
        if row["exces_significatif"]:
            label += " *"
        ax.annotate(label, (centroids.iloc[i].x, centroids.iloc[i].y), fontsize=6.5,
                    fontweight="bold", ha="center", va="center",
                    bbox=dict(boxstyle="round,pad=0.15", facecolor="white", alpha=0.85, edgecolor="none"))

    ax.set_title("Risque relatif de mortalite infantile par district (modele BYM)\n"
                  "Cote d'Ivoire, DHS 2021. * = exces de risque statistiquement significatif (IC95%)",
                  fontsize=13, fontweight="bold")
    ax.set_axis_off()
    plt.tight_layout()
    plt.savefig(os.path.join(MAP_DIR, "bym_risk_map.png"), dpi=220, bbox_inches="tight")
    plt.close()
    print("Carte sauvegardee.")


if __name__ == "__main__":
    run()
