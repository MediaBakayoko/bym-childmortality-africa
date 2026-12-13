# Cartographie bayesienne de la mortalite infantile. Cote d'Ivoire (modele BYM)

## Problematique
Comment identifier les territoires presentant une surmortalite infantile statistiquement
significative, au-dela du simple classement par taux bruts, en tenant compte de la structure
spatiale du risque (districts voisins partageant des facteurs communs) et de l'incertitude
d'echantillonnage ?

## Methode
Modele BYM (Besag, York, Mollie, 1991), standard de l'epidemiologie spatiale bayesienne, combine
deux effets aleatoires par district :
- un **effet spatial structure** (ICAR, Intrinsic Conditional Autoregressive) qui capture la
  correlation du risque avec les districts geographiquement adjacents,
- un **effet non structure** (bruit independant) qui capture la variabilite residuelle propre a
  chaque district.

Implementation : PyMC (MCMC, echantillonnage NUTS), parametrisation ICAR par differences locales
entre voisins directs (plus efficace numeriquement que l'inversion explicite d'une matrice de
precision dense, qui bloque le sampler sans compilateur C).

## Donnees
- **DHS Cote d'Ivoire 2021** (DHS-8) : microdonnees individuelles de mortalite infantile,
  agregees et ponderees par district (14 districts).
- **GADM 4.1 niveau 1** : limites administratives et structure de voisinage spatial
  (contiguite Queen, via `libpysal`).

## Resultats cles
Taux de mortalite infantile national brut : **65,5 pour 1000 naissances**.

**3 districts avec exces de risque statistiquement significatif** (intervalle de confiance a 95%
entierement superieur a 1) :
| District | Risque relatif (BYM) | IC95% |
|---|---|---|
| Denguélé | 1,51 | [1,24 ; 1,80] |
| Woroba | 1,46 | [1,18 ; 1,77] |
| Montagnes | 1,30 | [1,05 ; 1,58] |

**Districts avec risque significativement plus faible que la moyenne nationale** :
Comoé (0,44), Lagunes (0,56), Zanzan (0,62), Yamoussoukro (0,64).

Le modele confirme un clivage geographique net Nord-Ouest / Sud-Est, deja identifie en
statistique descriptive dans un projet anterieur, mais lui donne ici une base statistique
rigoureuse : la correction bayesienne lisse les estimations bruitees des petites districts tout
en preservant les ecarts reels, et l'intervalle de confiance permet de distinguer un vrai exces
de risque d'une simple fluctuation d'echantillonnage.

## Limites
- Seulement 14 unites spatiales (districts DHS de Cote d'Ivoire) : un modele BYM gagne en
  puissance statistique avec davantage d'unites. Une demande d'extension a 6 pays supplementaires
  (Benin, Burkina Faso, Cameroun, Ghana, Mali, Senegal) a ete soumise au DHS Program et est en
  cours de revue ; ce depot sera mis a jour des approbation.
- Les coordonnees GPS des grappes DHS sont volontairement deplacees pour proteger la
  confidentialite des menages ; l'analyse se fait donc au niveau districtal, pas au niveau du
  point GPS exact.
- Sans compilateur C/C++ disponible sur la machine d'execution, l'echantillonnage MCMC tourne
  en mode Python pur (PyTensor), nettement plus lent qu'avec compilation native. Fonctionnel
  mais a prendre en compte pour l'extension multi-pays (temps de calcul plus long).

## Reproductibilite
```bash
pip install -r requirements.txt
python src/01_prepare_data.py
python src/02_spatial_weights.py
python src/03_bym_model.py
python src/04_mapping.py
python src/05_model_comparison.py
python src/06_atlas.py
```

## Comparaison de modeles
Au-dela du BYM, ce depot compare quatre approches (SMR brut, SAR, SEM, BYM) pour montrer
l'effet du choix methodologique sur l'estimation finale. Voir
`reports/model_comparison.csv`, `reports/model_comparison_summary.txt` et
`reports/figures/model_comparison_plot.png`. SAR trouve une autocorrelation spatiale moderee sur
le taux brut (rho=0,345), tandis que SEM trouve une autocorrelation residuelle quasi nulle une
fois les covariables incluses (lambda=-0,035), ce qui suggere que l'essentiel du pattern spatial
est explique par les covariables observees (pauvrete, instruction maternelle, ruralite) plutot
que par des facteurs spatiaux non observes.

## Atlas cartographique
En complement de la carte de risque BYM (`reports/maps/bym_risk_map.png`), un atlas plus large
est disponible : taux bruts (`atlas_taux_brut.png`), structure de voisinage
(`adjacency_structure.png`), et covariables districtales (`atlas_covariables.png` : pauvrete,
instruction maternelle, ruralite).

## Rapport scientifique
Voir [`ARTICLE.md`](ARTICLE.md) (francais) et [`ARTICLE_EN.md`](ARTICLE_EN.md) (anglais).

## Auteur
Media Marcel Bakayoko. Expert geomatique / donnees geospatiales & agricoles / GeoAI / Suivi-Evaluation.

## Licence des donnees
DHS Program : usage academique/recherche sous accord d'utilisation DHS, redistribution des
microdonnees individuelles interdite (seules des donnees agregees par district sont versionnees
ici). GADM 4.1 : libre pour usage non commercial.
