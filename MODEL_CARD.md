# Model Card - Prévision de l’IPC alimentaire marocain

**Usage prévu** — Démonstration de prévision à un mois et suivi des tendances par ville. L’unité est le point d’indice. La cible correspond à la division 01, base 100 en 2017.

**Données** — 2 088 observations mensuelles sur 18 villes, de janvier 2017 à août 2026. Les valeurs viennent du Haut-Commissariat au Plan. [Jeu de données HCP, licence ODbL](https://data.gov.ma/data/fr/dataset/data_i4166)

## Évaluation

Le modèle estime une variation en points, ajoutée au dernier IPC connu. Les entrées sont construites à partir des 13 mois précédant la cible et du mois calendaire. L’entraînement s’arrête en décembre 2023. La validation couvre 2024 et le test couvre janvier 2025 à août 2026. Chaque essai simule une prévision un mois à la fois, après publication de l’observation précédente.

| Candidat | MAE validation | MAE test |
|---|---:|---:|
| Dernière valeur | 1.434 | 1.680 |
| Régression Ridge | 1.718 | 1.606 |
| AutoML FLAML | 1.366 | 1.820 |

Candidat sélectionné en validation : **AutoML FLAML**. Modèle servi : **Dernière valeur**. Le déploiement garde la dernière valeur si le candidat choisi dégrade l’erreur sur le test. Les autres scores de test servent à l’analyse, sans choisir un autre modèle après observation de cette période.

## Explication

SHAP et LIME décrivent le candidat **AutoML FLAML**. Pour Casablanca en 2026-08, il prévoit **121.935** et la valeur observée est **121.600**. Les contributions SHAP de cette prévision et les trois essais LIME sont consignés dans `reports/xai.json`. La règle de référence prévoit le dernier IPC connu.

## Limites

L’IPC est un agrégat et couvre le panier alimentaire. Les variables sont des indices passés et le calendrier. Les explications reflètent leur contribution au modèle, sans attribution causale aux prix, au climat ou aux fournisseurs. Les perturbations de SHAP et de LIME peuvent combiner des indices historiquement liés. Une mise en service opérationnelle requiert les dates réelles de publication et une évaluation sur de nouveaux mois.

## Traçabilité

- SHA-256 du CSV : `1ee423be385ee59be0a4c114d8b60a157c032fe49a89f47c8f7e37614557ff3e`
- SHA-256 du modèle servi : `d09311a8c8f101e7aa9706406b9be836e104810cff2e03188cab5bddffa3232b`
- SHA-256 du candidat expliqué : `89e10057a950e3bf48e06d3c9ae122c9fd555deae6e3c28aba0eb292dfb05524`
