# Projet MLOps - Open Data Maroc

**Sujet de travail** — Prévoir l’indice mensuel des prix des produits alimentaires et des boissons non alcoolisées dans les villes marocaines.

À partir des indices déjà publiés pour une ville, peut-on prévoir celui du mois suivant avec une erreur inférieure à une prévision qui reconduit la dernière valeur connue ?

Le classeur du Haut-Commissariat au Plan contient 116 mois, de janvier 2017 à août 2026. Pour la division alimentaire (01), les 18 villes disposent chacune des 116 valeurs, soit 2 088 observations ville-mois avant la construction des variables. Le périmètre statistique de la division et la licence sont documentés sur le portail. [Jeu de données officiel HCP](https://data.gov.ma/data/fr/dataset/data_i4166)

## Contenu

- `data/raw/` contient le classeur officiel et ses métadonnées.
- `docs/01-choix-dataset.md` consigne la vérification des données et la première décision de modélisation.
- `PROJECT_STEPS.md` indique où le projet en est.
