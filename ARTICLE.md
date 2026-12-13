# Ou se cache vraiment la surmortalite infantile en Cote d'Ivoire ? Ce que revele un modele bayesien spatial

*Media Marcel Bakayoko. Expert geomatique / donnees geospatiales & agricoles / GeoAI / Suivi-Evaluation*

## Le probleme du classement brut

Classer des districts par taux de mortalite infantile observe est trompeur : une petite district
avec peu de naissances peut afficher un taux tres eleve ou tres bas simplement par hasard
statistique, pas parce que sa situation sanitaire est reellement differente. Le modele BYM
(Besag, York, Mollie, 1991), reference de l'epidemiologie spatiale bayesienne, corrige ce
probleme en combinant deux informations : la structure spatiale (les districts voisins
partagent souvent des facteurs communs, climat, acces aux soins, reseau routier) et le bruit
d'echantillonnage propre a chaque district.

## Les donnees : DHS Cote d'Ivoire 2021

A partir des microdonnees individuelles de l'enquete demographique et de sante (DHS-8, 2021),
agregees et ponderees par les 14 districts administratives du pays, j'ai construit un modele BYM
avec PyMC (Python), en utilisant la structure de voisinage geographique entre districts (limites
GADM 4.1) comme information spatiale.

## Resultat : un clivage Nord-Ouest clairement identifie, avec preuve statistique

![Carte du risque relatif BYM](reports/maps/bym_risk_map.png)

Le taux de mortalite infantile national brut s'etablit a **65,5 pour 1000 naissances vivantes**.
Mais la question scientifique interessante n'est pas le taux moyen : c'est de savoir ou l'exces
de risque est **statistiquement reel**, pas seulement une fluctuation d'echantillonnage.

Trois districts ressortent avec un intervalle de confiance a 95% entierement superieur a 1 (donc
un exces de risque confirme) :
- **Denguélé** : risque relatif 1,51 (IC95% [1,24 ; 1,80])
- **Woroba** : risque relatif 1,46 (IC95% [1,18 ; 1,77])
- **Montagnes** : risque relatif 1,30 (IC95% [1,05 ; 1,58])

A l'oppose, quatre districts affichent un risque significativement plus faible que la moyenne
nationale : Comoé (0,44), Lagunes (0,56), Zanzan (0,62), Yamoussoukro (0,64).

## Pourquoi la correction bayesienne change la lecture

Sans correction, une district avec peu de naissances peut afficher un taux brut extreme (tres
haut ou tres bas) simplement par petit effectif. Le modele BYM "emprunte de la force" aux
districts voisins pour stabiliser l'estimation, tout en preservant les ecarts reels quand ils
sont soutenus par les donnees. C'est precisement ce qui permet de distinguer un vrai probleme
de sante publique districtal d'un artefact statistique.

## Ce que cela signifie concretement

Le clivage Nord-Ouest (Denguélé, Woroba, Montagnes) versus Sud-Est (Comoé, Lagunes, Abidjan)
n'est donc pas une impression issue d'une carte brute : c'est une difference statistiquement
confirmee, qui justifie un ciblage prioritaire des interventions de sante maternelle et
infantile sur ces trois districts specifiquement, plutot qu'une approche uniforme au niveau
national.

## Et ensuite ?

Ce modele est le premier d'une serie de projets de demographie spatiale bayesienne prevus :
paludisme, pauvrete territoriale, mortalite maternelle, vulnerabilite climatique. Une extension
de ce premier modele a six pays supplementaires d'Afrique de l'Ouest (Benin, Burkina Faso,
Cameroun, Ghana, Mali, Senegal) est en cours aupres du DHS Program, pour renforcer la puissance
statistique du modele avec davantage d'unites spatiales. Mise a jour a venir des approbation.

## Limites methodologiques

- 14 unites spatiales (districts) : un modele BYM gagne en robustesse avec davantage d'unites
  geographiques. L'extension multi-pays en cours vise a corriger cette limite.
- Les coordonnees GPS des grappes DHS sont volontairement deplacees pour proteger la
  confidentialite des menages enquetes ; l'analyse reste donc au niveau districtal.

---
*Source : DHS Program (enquete DHS-8 Cote d'Ivoire 2021, usage academique sous accord
d'utilisation DHS). Limites administratives : GADM 4.1.*
