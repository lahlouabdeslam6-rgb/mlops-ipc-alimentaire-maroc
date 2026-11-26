# Étape 1 - Choix du jeu de données

Le sujet retenu pour démarrer est la prévision, à un mois, de l’IPC de la division « Produits alimentaires et boissons non alcoolisées » par ville. L’indice est une mesure relative en base 100 (2017). La cible sera la valeur de cet indice en points au mois suivant.

## Vérifications du 26 novembre 2026

| Contrôle | Résultat |
|---|---|
| Producteur et licence | HCP, Open Database License (ODbL) selon le portail |
| Classeur analysé | `I_I4166_data.xlsx`, onglet `Data` |
| En-tête | `Villes`, `Divisions et groupes de produits`, puis 116 colonnes mensuelles en ordre décroissant |
| Période | Janvier 2017 à août 2026 inclus |
| Clés originales ville ou national × division ou groupe | 2 744 clés uniques |
| Division (01) | 18 villes et un agrégat national |
| Périmètre de travail | 18 villes × 116 valeurs numériques, soit 2 088 observations ville-mois. L’agrégat national est gardé à part |

Le classeur NARSA 2024 a été vérifié. Ses cinq lignes d’indicateurs sont des totaux annuels ventilés entre agglomération et hors agglomération. Pour Tensift, trois classeurs mensuels étaient disponibles dans la fiche consultée. Le jeu HCP fournit un historique plus long pour évaluer une prévision sur des périodes postérieures à l’entraînement.

## Prochaine étape

Passer du tableau large aux colonnes `ville`, `mois` et `ipc_alimentaire`. Vérifier l’ordre et la continuité des mois. Les variables du futur modèle utiliseront uniquement les indices disponibles au moment de la prévision.

Découpage de travail envisagé pour toutes les villes. Entraînement jusqu’à décembre 2023, validation sur 2024, test sur janvier 2025 à août 2026. Ces bornes portent sur le mois cible. Évaluer en premier la dernière valeur connue et la valeur du même mois un an plus tôt. Comparer en MAE, exprimée en points d’IPC, complétée par les erreurs par ville. Les modèles seront évalués à horizon d’un mois avec le même historique disponible par prédiction.

- [IPC mensuel du HCP](https://data.gov.ma/data/fr/dataset/data_i4166)
- [Statistiques des accidents NARSA 2024](https://data.gov.ma/data/fr/dataset/statistiques-des-accidents-de-la-circulation-routiere-2024)
- [Situation journalière des barrages du Tensift](https://data.gov.ma/data/dataset/situation-journaliere-des-barrages-dans-le-bassin-du-tensift)
