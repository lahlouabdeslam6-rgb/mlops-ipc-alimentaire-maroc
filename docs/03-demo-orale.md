# Oral - 15 minutes et 5 minutes de questions

| Temps | Contenu | À montrer |
|---|---|---|
| 0:00–2:00 | Le panier alimentaire et l’intérêt d’anticiper une tendance par ville | La question « Peut-on faire mieux que le mois précédent ? » |
| 2:00–4:00 | Source HCP, périmètre et cible | 18 villes, 116 mois et une ligne par ville et par mois |
| 4:00–6:00 | Évaluation chronologique et règles simples | Train jusqu’à 2023, validation 2024, test 2025–août 2026 |
| 6:00–9:00 | Régression Ridge, AutoML et résultat | Tableau MAE dans le README, courbes de Casablanca |
| 9:00–12:00 | Démonstration du service et de la règle de qualité | Swagger, exemple Casablanca 2026-08, puis seuil impossible |
| 12:00–14:00 | Explications du challenger et traçabilité | SHAP, stabilité de LIME, Model Card et registre |
| 14:00–15:00 | Limites et décision | Service de référence, nouveau test nécessaire avant promotion d’un autre modèle |

## Démo à répéter

1. Lancer le serveur indiqué dans le README avant l’oral. Ouvrir `/docs` et envoyer `POST /predict` avec `{"ville":"Casablanca","mois_cible":"2026-08"}`.
2. Montrer le mois de référence, le modèle et la prévision. Ouvrir `reports/casablanca_test.png` pour comparer les courbes sur l’ensemble de la période.
3. Exécuter `python src/quality.py --max-mae 0` pour illustrer un refus volontaire. La commande standard `python src/quality.py` donne la décision réelle.
4. Ouvrir `reports/shap_casablanca.png` et `reports/lime_casablanca.html`. Préciser que ces deux explications concernent le candidat FLAML, tandis que le modèle de référence reprend directement l’indice du mois précédent.
5. Afficher le statut GitHub Actions et le registre MLflow. En cas d’indisponibilité réseau pendant l’oral, utiliser les JSON et les graphiques générés localement.

## Q&A

**Que signifie 120 ?** L’indice du panier est supérieur de 20 % à sa base 2017. Un passage de 120 à 121 représente un point d’indice et une variation d’environ 0,83 % sur ce mois.

**Pourquoi utiliser les dates plutôt qu’un découpage aléatoire ?** Pour mesurer une prévision sur des mois futurs et empêcher que des observations plus récentes influencent l’entraînement.

**Pourquoi choisir la dernière valeur en service ?** FLAML a la plus petite MAE de validation parmi les candidats. Sa MAE de test dépasse celle de la dernière valeur, donc la règle de service garde la référence. Ridge obtient un meilleur score sur ce même test et pourra être évalué sur une nouvelle période.

**À quoi servent SHAP et LIME ?** À expliquer comment les variables dérivées de l’historique contribuent à la prévision du challenger. La Model Card précise le lien avec l’expérience et les limites de l’interprétation.

**Comment rejouer le projet ?** La source et le pipeline sont versionnés par Git et DVC. Les commandes du README recréent les données et les artefacts. Prefect coordonne les calculs et GitHub Actions vérifie automatiquement le dépôt.
