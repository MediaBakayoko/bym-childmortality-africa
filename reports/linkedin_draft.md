# Post LinkedIn - brouillon en francais (a valider)

🗺️ MODELISATION BAYESIENNE SPATIALE : OU SE CACHE VRAIMENT LA SURMORTALITE INFANTILE EN COTE D'IVOIRE ?

Je demarre une nouvelle serie de projets de demographie spatiale bayesienne, en commencant par
un modele BYM (Besag-York-Mollie, 1991), standard international de l'epidemiologie spatiale.

🎯 Le probleme : classer des districts par taux brut de mortalite infantile est trompeur. Un
petit district peut afficher un taux extreme simplement par hasard statistique, sans que sa
situation sanitaire soit reellement differente.

📊 Methode : a partir des microdonnees DHS Cote d'Ivoire 2021 (14 districts), j'ai construit un
modele BYM avec Python (PyMC), combinant un effet spatial structure (les districts voisins
partagent souvent des facteurs communs) et un effet de bruit statistique, pour distinguer un
vrai exces de risque d'une simple fluctuation d'echantillonnage.

📌 Resultats :
• Taux national brut : 65,5 pour 1000 naissances
• 3 districts avec exces de risque STATISTIQUEMENT confirme (intervalle de confiance a 95%) :
  Denguélé (RR=1,51), Woroba (RR=1,46), Montagnes (RR=1,30)
• 4 districts significativement plus favorables : Comoé, Lagunes, Zanzan, Yamoussoukro

💡 La difference avec une carte brute : le modele bayesien confirme que le clivage Nord-Ouest
observe n'est pas un artefact statistique mais un vrai probleme de sante publique au niveau du district,
ce qui justifie un ciblage prioritaire des interventions sur ces 3 districts precisement.

📈 Prochaine etape : extension du modele a 6 autres pays d'Afrique de l'Ouest (Benin, Burkina
Faso, Cameroun, Ghana, Mali, Senegal), demande en cours aupres du DHS Program, pour renforcer
la robustesse statistique avec davantage d'unites spatiales.

💻 Code complet, methodologie et carte en open-source :
🔗 https://github.com/MediaBakayoko/bym-childmortality-africa

#GeoAI #DemographieSpatiale #StatistiqueBayesienne #SantePublique #Afrique #DataScience #DHS #BYM
