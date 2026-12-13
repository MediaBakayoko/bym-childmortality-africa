"""
03_bym_model.py - Modele spatial bayesien BYM (Besag-York-Mollie) pour estimer les risques
relatifs de mortalite infantile par region en Cote d'Ivoire, en combinant un effet spatial
structure (correlation avec les regions voisines, parametrisation ICAR) et un effet non
structure (bruit aleatoire).

Reference : Besag, J., York, J., Mollie, A. (1991). "Bayesian image restoration, with two
applications in spatial statistics." Annals of the Institute of Statistical Mathematics.

Parametrisation ICAR (Intrinsic CAR) via la densite conditionnelle locale, plus efficace que
l'inversion explicite de la matrice de precision globale (evite le goulot d'etranglement
observe avec pm.MvNormal + matrix_inverse, qui recalcule une inversion 14x14 a chaque
evaluation de gradient NUTS et bloque le sampler en l'absence de compilateur C).

Sortie : reports/bym_results.csv, reports/figures/bym_trace.png, reports/bym_summary.txt
"""
import os
import numpy as np
import pandas as pd
import pymc as pm
import pytensor.tensor as pt
import arviz as az

BASE = os.path.join(os.path.dirname(__file__), "..")
DATA_DIR = os.path.join(BASE, "data", "processed")
REPORT_DIR = os.path.join(BASE, "reports")
FIG_DIR = os.path.join(REPORT_DIR, "figures")
os.makedirs(FIG_DIR, exist_ok=True)


def run():
    mort = pd.read_csv(os.path.join(DATA_DIR, "mortality_by_region_civ.csv"))
    adj = pd.read_csv(os.path.join(DATA_DIR, "adjacency_matrix_civ.csv"), index_col=0)

    mort = mort.set_index("region_nom").reindex(adj.index)
    mort.index.name = "region_nom"
    mort = mort.reset_index()
    assert mort["region_nom"].tolist() == list(adj.index), "Ordre des regions desaligne"

    n = len(mort)
    deces_obs = mort["deces"].values.astype(int)
    naissances = mort["naissances"].values.astype(float)

    taux_national = deces_obs.sum() / naissances.sum()
    deces_attendus = naissances * taux_national
    print(f"Taux de mortalite national (brut) : {taux_national*1000:.1f} pour 1000 naissances")

    W = adj.values.astype(float)
    # Liste des paires de voisins (i<j), utilisee pour la penalite ICAR par differences locales
    node1, node2 = np.where(np.triu(W) > 0)
    n_edges = len(node1)
    print(f"{n_edges} paires de voisins (aretes) dans le graphe")

    with pm.Model() as bym_model:
        tau_spatial = pm.Gamma("tau_spatial", alpha=1.0, beta=1.0)
        sigma_spatial = pm.Deterministic("sigma_spatial", 1.0 / pm.math.sqrt(tau_spatial))
        tau_iid = pm.Gamma("tau_iid", alpha=1.0, beta=1.0)
        sigma_iid = pm.Deterministic("sigma_iid", 1.0 / pm.math.sqrt(tau_iid))

        # Parametrisation ICAR standard (plus efficace que la MvNormal dense) : penalite basee
        # uniquement sur les differences entre voisins directs (structure creuse du graphe),
        # plus une contrainte de somme nulle pour l'identifiabilite.
        phi_raw = pm.Normal("phi_raw", mu=0, sigma=1, shape=n)
        phi = pm.Deterministic("phi", phi_raw - pm.math.mean(phi_raw))

        diff = phi[node1] - phi[node2]
        pm.Potential("icar_penalty", -0.5 * tau_spatial * pt.sum(diff ** 2))

        theta = pm.Normal("theta", mu=0, sigma=sigma_iid, shape=n)

        alpha0 = pm.Normal("alpha0", mu=0, sigma=5)

        log_rr = alpha0 + phi * sigma_spatial + theta
        mu = deces_attendus * pm.math.exp(log_rr)

        pm.Poisson("deces_likelihood", mu=mu, observed=deces_obs)

        # cores=1 (sequentiel) : evite un deadlock du multiprocessing PyMC observe sous
        # Windows sans compilateur C, ou les processus workers restent bloques sans avancer.
        trace = pm.sample(1500, tune=1000, chains=2, target_accept=0.9, random_seed=42,
                           progressbar=True, cores=1)

    summary = az.summary(trace, var_names=["alpha0", "sigma_spatial", "sigma_iid"])
    print(summary)

    rr_samples = np.exp(trace.posterior["alpha0"].values[..., None] +
                         trace.posterior["phi"].values * trace.posterior["sigma_spatial"].values[..., None] +
                         trace.posterior["theta"].values)
    rr_mean = rr_samples.mean(axis=(0, 1))
    rr_lower = np.percentile(rr_samples, 2.5, axis=(0, 1))
    rr_upper = np.percentile(rr_samples, 97.5, axis=(0, 1))

    results = mort[["region_nom", "naissances", "deces", "taux_mortalite_pour1000"]].copy()
    results["deces_attendus"] = deces_attendus
    results["risque_relatif_bym"] = rr_mean
    results["RR_IC95_bas"] = rr_lower
    results["RR_IC95_haut"] = rr_upper
    results["exces_significatif"] = results["RR_IC95_bas"] > 1.0
    results = results.sort_values("risque_relatif_bym", ascending=False)

    print(results.round(3).to_string(index=False))
    results.to_csv(os.path.join(REPORT_DIR, "bym_results.csv"), index=False)

    with open(os.path.join(REPORT_DIR, "bym_summary.txt"), "w", encoding="utf-8") as f:
        f.write(f"Modele BYM - mortalite infantile, Cote d'Ivoire (DHS 2021)\n")
        f.write(f"Taux national brut : {taux_national*1000:.1f} pour 1000 naissances\n\n")
        f.write(summary.to_string())
        f.write("\n\nRegions avec exces de risque significatif (IC95% > 1) :\n")
        f.write(results[results["exces_significatif"]][["region_nom", "risque_relatif_bym"]].to_string(index=False))

    az.plot_trace(trace, var_names=["alpha0", "sigma_spatial", "sigma_iid"])
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    plt.tight_layout()
    plt.savefig(os.path.join(FIG_DIR, "bym_trace.png"), dpi=150)
    plt.close()

    return results, trace


if __name__ == "__main__":
    run()
