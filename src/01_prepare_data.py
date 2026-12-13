"""
01_prepare_data.py - Prepare les donnees agregees de mortalite infantile par region pour la
Cote d'Ivoire (DHS 2021), avec ponderation des poids d'enquete, en preparation d'un modele
spatial bayesien BYM (Besag-York-Mollie).

Reutilise les microdonnees individuelles deja traitees dans le projet demographic-ml-africa
(voir note README sur la source des donnees).

Sortie : data/processed/mortality_by_region_civ.csv
"""
import os
import numpy as np
import pandas as pd

BASE = os.path.join(os.path.dirname(__file__), "..")
OUT_DIR = os.path.join(BASE, "data", "processed")
os.makedirs(OUT_DIR, exist_ok=True)

SOURCE_CHILD_PATH = r"C:\Users\ASUS\demographic-ml-africa\data\processed\child_mortality.csv"

REGION_MAP_DHS_CIV = {
    1: "Abidjan", 2: "Yamoussoukro", 3: "Bas-Sassandra", 4: "Comoé", 5: "Denguélé",
    6: "Gôh-Djiboua", 7: "Lacs", 8: "Lagunes", 9: "Montagnes", 10: "Sassandra-Marahoué",
    11: "Savanes", 12: "ValléeduBandama", 13: "Woroba", 14: "Zanzan",
}


def run():
    child = pd.read_csv(SOURCE_CHILD_PATH)

    agg = child.groupby("region").apply(
        lambda g: pd.Series({
            "naissances": len(g),
            "deces": g["deces"].sum(),
            "deces_pondere": np.average(g["deces"], weights=g["poids_femme"]) * len(g),
            "taux_mortalite_pour1000": 1000 * np.average(g["deces"], weights=g["poids_femme"]),
        }), include_groups=False
    ).reset_index()

    agg["region_nom"] = agg["region"].map(REGION_MAP_DHS_CIV)
    agg["pays"] = "Cote d'Ivoire"
    agg["annee_enquete"] = 2021

    print(agg.sort_values("taux_mortalite_pour1000", ascending=False).to_string(index=False))
    agg.to_csv(os.path.join(OUT_DIR, "mortality_by_region_civ.csv"), index=False)
    print(f"\n{len(agg)} regions sauvegardees.")
    return agg


if __name__ == "__main__":
    run()
