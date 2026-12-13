"""
05_model_comparison.py - Compare quatre approches pour estimer le risque de mortalite
infantile par region de Cote d'Ivoire :
  1. SMR brut (Standardized Mortality Ratio, sans aucune correction)
  2. SAR (Spatial Autoregressive model, autocorrelation sur la variable dependante)
  3. SEM (Spatial Error Model, autocorrelation sur le terme d'erreur)
  4. BYM (resultats deja obtenus dans 03_bym_model.py, repris pour comparaison)

Objectif pedagogique : montrer pourquoi le choix du modele spatial change l'interpretation,
et pourquoi BYM (modele hierarchique bayesien, specifique aux donnees de comptage) differe
methodologiquement de SAR/SEM (modeles de regression lineaire sur des taux agreges).

Sortie : reports/model_comparison.csv, reports/figures/model_comparison_plot.png
"""
import os
import numpy as np
import pandas as pd
import geopandas as gpd
import libpysal
from libpysal.weights import Queen
from spreg import ML_Lag, ML_Error
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

BASE = os.path.join(os.path.dirname(__file__), "..")
DATA_DIR = os.path.join(BASE, "data", "processed")
REPORT_DIR = os.path.join(BASE, "reports")
FIG_DIR = os.path.join(REPORT_DIR, "figures")

GADM_PATH = r"C:\Users\ASUS\demographic-ml-africa\data\raw\gadm_civ1\gadm41_CIV_1.json"
CHILD_PATH = r"C:\Users\ASUS\demographic-ml-africa\data\processed\child_mortality.csv"


def build_covariates():
    """Covariables regionales agregees : % quintile pauvre, % mere sans instruction, % rural."""
    child = pd.read_csv(CHILD_PATH)
    cov = child.groupby("region").agg(
        pct_quintile_pauvre=("quintile_richesse", lambda s: (s <= 2).mean() * 100),
        pct_mere_sans_instruction=("instruction_mere", lambda s: (s == 0).mean() * 100),
        pct_rural=("milieu", lambda s: (s == 2).mean() * 100),
    ).reset_index()
    return cov


def run():
    mort = pd.read_csv(os.path.join(DATA_DIR, "mortality_by_region_civ.csv"))
    adj = pd.read_csv(os.path.join(DATA_DIR, "adjacency_matrix_civ.csv"), index_col=0)
    bym = pd.read_csv(os.path.join(REPORT_DIR, "bym_results.csv"))
    cov = build_covariates()

    mort = mort.merge(cov, on="region", how="left")
    mort = mort.set_index("region_nom").reindex(adj.index)
    mort.index.name = "region_nom"
    mort = mort.reset_index()

    # 1. SMR brut : taux observe / taux national moyen attendu
    taux_national = mort["deces"].sum() / mort["naissances"].sum()
    mort["smr_brut"] = (mort["deces"] / mort["naissances"]) / taux_national

    gdf = gpd.read_file(GADM_PATH).sort_values("NAME_1").reset_index(drop=True)
    assert gdf["NAME_1"].tolist() == mort["region_nom"].tolist(), "desalignement"

    w = Queen.from_dataframe(gdf, use_index=False)
    w.transform = "r"

    X = mort[["pct_quintile_pauvre", "pct_mere_sans_instruction", "pct_rural"]].values
    y = mort["taux_mortalite_pour1000"].values.reshape(-1, 1)

    # 2. SAR (Spatial Lag Model) : y = rho*W*y + X*beta + epsilon
    sar = ML_Lag(y, X, w=w, name_y="taux_mortalite", name_x=["pct_pauvre", "pct_sans_instruction", "pct_rural"])
    mort["sar_predit"] = sar.predy.flatten()
    rho_sar = sar.rho

    # 3. SEM (Spatial Error Model) : y = X*beta + u, u = lambda*W*u + epsilon
    sem = ML_Error(y, X, w=w, name_y="taux_mortalite", name_x=["pct_pauvre", "pct_sans_instruction", "pct_rural"])
    mort["sem_predit"] = sem.predy.flatten()
    lambda_sem = sem.lam

    # 4. BYM (deja calcule) : fusionner
    mort = mort.merge(bym[["region_nom", "risque_relatif_bym", "RR_IC95_bas", "RR_IC95_haut"]], on="region_nom")

    print(f"SAR : rho (autocorrelation spatiale sur y) = {rho_sar:.3f}, pseudo-R2 = {sar.pr2:.3f}")
    print(f"SEM : lambda (autocorrelation spatiale sur erreur) = {lambda_sem:.3f}, pseudo-R2 = {sem.pr2:.3f}")
    print()

    comparison = mort[["region_nom", "taux_mortalite_pour1000", "smr_brut", "sar_predit",
                        "sem_predit", "risque_relatif_bym", "RR_IC95_bas", "RR_IC95_haut",
                        "pct_quintile_pauvre", "pct_mere_sans_instruction", "pct_rural"]]
    comparison = comparison.sort_values("risque_relatif_bym", ascending=False)
    print(comparison.round(3).to_string(index=False))
    comparison.to_csv(os.path.join(REPORT_DIR, "model_comparison.csv"), index=False)

    with open(os.path.join(REPORT_DIR, "model_comparison_summary.txt"), "w", encoding="utf-8") as f:
        f.write("Comparaison de modeles - mortalite infantile Cote d'Ivoire (DHS 2021)\n\n")
        f.write(f"SAR (Spatial Lag Model) : rho = {rho_sar:.3f}, pseudo-R2 = {sar.pr2:.3f}\n")
        f.write(f"SEM (Spatial Error Model) : lambda = {lambda_sem:.3f}, pseudo-R2 = {sem.pr2:.3f}\n\n")
        f.write("Note methodologique : SAR et SEM sont des modeles de regression lineaire sur\n")
        f.write("des taux agreges (approprie pour une variable continue), tandis que BYM est un\n")
        f.write("modele hierarchique bayesien specifiquement concu pour des donnees de comptage\n")
        f.write("(Poisson), avec un lissage spatial adapte aux petits effectifs. Pour une variable\n")
        f.write("de comptage comme le nombre de deces, BYM est methodologiquement plus adapte que\n")
        f.write("SAR/SEM, mais la comparaison illustre bien l'effet de la structure spatiale sur\n")
        f.write("l'estimation finale, quelle que soit l'approche choisie.\n\n")
        f.write(comparison.round(3).to_string(index=False))

    # Visualisation comparative
    fig, ax = plt.subplots(figsize=(12, 7))
    x = np.arange(len(comparison))
    ax.plot(x, comparison["smr_brut"], marker="o", label="SMR brut (sans correction)", color="gray")
    ax.plot(x, comparison["risque_relatif_bym"], marker="s", label="BYM (risque relatif corrige)", color="firebrick", linewidth=2)
    ax.axhline(1.0, color="black", linestyle="--", linewidth=1, label="Moyenne nationale (RR=1)")
    ax.set_xticks(x)
    ax.set_xticklabels(comparison["region_nom"], rotation=45, ha="right")
    ax.set_ylabel("Risque relatif / SMR")
    ax.set_title("Comparaison SMR brut vs BYM (risque relatif corrige)\nMortalite infantile par district, Cote d'Ivoire DHS 2021")
    ax.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "model_comparison_plot.png"), dpi=180)
    plt.close()

    return comparison


if __name__ == "__main__":
    run()
