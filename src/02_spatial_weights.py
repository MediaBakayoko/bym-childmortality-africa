"""
02_spatial_weights.py - Construit la matrice d'adjacence spatiale (structure de voisinage)
entre les 14 regions de Cote d'Ivoire, a partir des limites administratives GADM 4.1 niveau 1.
Necessaire pour le modele BYM (effet spatial structure).

Sortie : data/processed/adjacency_matrix_civ.csv, reports/maps/adjacency_structure.png
"""
import os
import geopandas as gpd
import numpy as np
import pandas as pd
import libpysal
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = os.path.join(os.path.dirname(__file__), "..")
OUT_DIR = os.path.join(BASE, "data", "processed")
MAP_DIR = os.path.join(BASE, "reports", "maps")
os.makedirs(OUT_DIR, exist_ok=True)
os.makedirs(MAP_DIR, exist_ok=True)

GADM_PATH = r"C:\Users\ASUS\demographic-ml-africa\data\raw\gadm_civ1\gadm41_CIV_1.json"


def run():
    gdf = gpd.read_file(GADM_PATH)
    gdf = gdf.sort_values("NAME_1").reset_index(drop=True)
    print(f"{len(gdf)} regions : {gdf['NAME_1'].tolist()}")

    # Matrice de contiguite Queen (partage d'une frontiere ou d'un sommet)
    w = libpysal.weights.Queen.from_dataframe(gdf, use_index=False)
    w.transform = "b"  # binaire, pas standardise

    n = len(gdf)
    adj = np.zeros((n, n), dtype=int)
    for i, neighbors in w.neighbors.items():
        for j in neighbors:
            adj[i, j] = 1

    # Verifier que chaque region a au moins 1 voisin (sinon BYM instable)
    n_voisins = adj.sum(axis=1)
    print("Nombre de voisins par region :")
    for i, name in enumerate(gdf["NAME_1"]):
        print(f"  {name}: {n_voisins[i]} voisins")
    if (n_voisins == 0).any():
        print("ATTENTION : au moins une region est isolee (0 voisin) - a corriger avant BYM.")

    adj_df = pd.DataFrame(adj, index=gdf["NAME_1"], columns=gdf["NAME_1"])
    adj_df.to_csv(os.path.join(OUT_DIR, "adjacency_matrix_civ.csv"))

    # Visualisation de la structure de voisinage
    fig, ax = plt.subplots(figsize=(10, 10))
    gdf.plot(ax=ax, color="whitesmoke", edgecolor="black", linewidth=0.8)
    centroids = gdf.geometry.centroid
    for i, neighbors in w.neighbors.items():
        for j in neighbors:
            if j > i:
                ax.plot([centroids.iloc[i].x, centroids.iloc[j].x],
                        [centroids.iloc[i].y, centroids.iloc[j].y], color="firebrick", linewidth=1)
    for i, name in enumerate(gdf["NAME_1"]):
        ax.annotate(name, (centroids.iloc[i].x, centroids.iloc[i].y), fontsize=7.5, fontweight="bold",
                    ha="center", bbox=dict(boxstyle="round,pad=0.15", facecolor="white", alpha=0.8, edgecolor="none"))
    ax.set_title("Structure de voisinage spatial (contiguite Queen)\nDistricts de Cote d'Ivoire, base pour le modele BYM")
    ax.set_axis_off()
    plt.tight_layout()
    plt.savefig(os.path.join(MAP_DIR, "adjacency_structure.png"), dpi=200)
    plt.close()

    return adj_df, gdf


if __name__ == "__main__":
    run()
