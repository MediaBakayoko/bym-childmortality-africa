"""
06_atlas.py - Atlas cartographique complet pour le projet mortalite infantile :
  1. Carte des taux de mortalite bruts par region
  2. Carte du risque relatif BYM (deja produite dans 04_mapping.py, reprise ici)
  3. Carte des covariables (pct pauvrete, pct sans instruction, pct rural)
  4. Carte de la structure de voisinage (deja produite dans 02_spatial_weights.py)

Sortie : reports/maps/atlas_taux_brut.png, reports/maps/atlas_covariables.png
"""
import os
import geopandas as gpd
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = os.path.join(os.path.dirname(__file__), "..")
REPORT_DIR = os.path.join(BASE, "reports")
MAP_DIR = os.path.join(REPORT_DIR, "maps")
os.makedirs(MAP_DIR, exist_ok=True)

GADM_PATH = r"C:\Users\ASUS\demographic-ml-africa\data\raw\gadm_civ1\gadm41_CIV_1.json"


def labeled_map(ax, gdf, column, title, cmap="YlOrRd", fmt="{:.1f}"):
    gdf.plot(column=column, cmap=cmap, ax=ax, edgecolor="black", linewidth=0.7, legend=True,
              legend_kwds={"shrink": 0.6})
    centroids = gdf.geometry.representative_point()
    for i, row in gdf.iterrows():
        label = f"{row['NAME_1']}\n{fmt.format(row[column])}"
        ax.annotate(label, (centroids.iloc[i].x, centroids.iloc[i].y), fontsize=6, fontweight="bold",
                    ha="center", va="center",
                    bbox=dict(boxstyle="round,pad=0.12", facecolor="white", alpha=0.85, edgecolor="none"))
    ax.set_title(title, fontsize=11, fontweight="bold")
    ax.set_axis_off()


def run():
    comparison = pd.read_csv(os.path.join(REPORT_DIR, "model_comparison.csv"))
    gdf = gpd.read_file(GADM_PATH)
    gdf = gdf.merge(comparison, left_on="NAME_1", right_on="region_nom", how="left")

    # Carte 1 : taux brut de mortalite
    fig, ax = plt.subplots(figsize=(10, 10))
    labeled_map(ax, gdf, "taux_mortalite_pour1000", "Taux de mortalite infantile brut\n(pour 1000 naissances, DHS 2021, par district)")
    plt.tight_layout()
    plt.savefig(os.path.join(MAP_DIR, "atlas_taux_brut.png"), dpi=200, bbox_inches="tight")
    plt.close()

    # Carte 2x2 covariables
    fig, axes = plt.subplots(1, 3, figsize=(20, 8))
    labeled_map(axes[0], gdf, "pct_quintile_pauvre", "% menages quintile pauvre\n(2 quintiles les plus bas)", cmap="Oranges")
    labeled_map(axes[1], gdf, "pct_mere_sans_instruction", "% meres sans instruction", cmap="Purples")
    labeled_map(axes[2], gdf, "pct_rural", "% population rurale", cmap="Greens")
    plt.tight_layout()
    plt.savefig(os.path.join(MAP_DIR, "atlas_covariables.png"), dpi=180, bbox_inches="tight")
    plt.close()

    print("Atlas genere : atlas_taux_brut.png, atlas_covariables.png")


if __name__ == "__main__":
    run()
