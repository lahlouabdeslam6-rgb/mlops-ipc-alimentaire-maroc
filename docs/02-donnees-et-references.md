# Étape 2 - Préparation et prévisions de référence

## Données préparées

Le script lit la division alimentaire (01) du classeur HCP, écarte l'agrégat national et transforme les colonnes de dates en lignes. Il contrôle la continuité des mois, l'unicité des séries et la présence d'un indice numérique positif pour chaque ville et chaque mois. Le résultat contient 2 088 lignes de janvier 2017 à août 2026, triées par ville puis par mois.

Git conserve le descripteur DVC des deux classeurs bruts et la recette de calcul. DVC conserve les copies locales par empreinte. Toute modification des données ou d'un script concerné entraîne le recalcul de l'étape correspondante.

## Découpage et résultats

Chaque prédiction concerne un seul mois. Pour un mois cible donné, les deux méthodes emploient la dernière valeur publiée ou la valeur du même mois un an plus tôt. On simule une prévision faite après la publication de l'indice du mois précédent. Les dates de publication réelles et leurs variations demanderont une vérification avant un usage opérationnel.

| Période cible | Observations | MAE dernière valeur | MAE même mois l'année précédente |
|---|---:|---:|---:|
| Validation, janvier à décembre 2024 | 216 | 1,434 | 2,485 |
| Test, janvier 2025 à août 2026 | 360 | 1,680 | 2,794 |

La MAE est l'écart absolu moyen en points d'IPC. La dernière valeur est retenue sur la validation 2024. La mesure du test est enregistrée comme repère. Les choix de variables et d'hyperparamètres du futur modèle se feront avec les données jusqu'à fin 2023 et la validation 2024.

## Relancer

Depuis le dossier du projet, dans un environnement Python avec les dépendances de `requirements.txt` et les classeurs officiels dans `data/raw/` :

```powershell
dvc repro
dvc status
```

Les résultats se trouvent dans `reports/data_quality.json` et `reports/baselines.json`. Les prévisions détaillées se trouvent dans `reports/baseline_predictions.csv`. Le cache DVC est local. Les fichiers bruts peuvent être récupérés depuis la fiche officielle. [Jeu de données HCP](https://data.gov.ma/data/fr/dataset/data_i4166)
