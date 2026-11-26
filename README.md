# Prévision de l’IPC alimentaire au Maroc

Une prévision à un mois par ville, à partir de l’historique publié par le Haut-Commissariat au Plan. Le projet mesure si un modèle améliore la dernière valeur connue, puis sert la prévision qui respecte la règle de qualité.

La source couvre 18 villes et 116 mois, de janvier 2017 à août 2026, soit 2 088 observations pour la division « Produits alimentaires et boissons non alcoolisées ». [HCP, IPC mensuel base 100 en 2017, ODbL](https://data.gov.ma/data/fr/dataset/data_i4166)

## Résultat expérimental

| Candidat | MAE validation 2024 | MAE test 2025-août 2026 |
|---|---:|---:|
| Dernière valeur | 1,434 | 1,680 |
| Régression Ridge | 1,718 | 1,606 |
| AutoML FLAML | 1,366 | 1,820 |

FLAML a été sélectionné sur la validation. Le test chronologique a ensuite déclenché le retour à la **dernière valeur**. Ridge est présenté dans le tableau, sans le sélectionner après avoir vu le test. Les MAE sont en points d’IPC.

## Rejouer sous Windows PowerShell

Utiliser Python 3.12. Le premier appel télécharge les deux classeurs HCP épinglés ou vérifie ceux du dossier local. Si le HCP remplace ces fichiers, récupérer la copie de référence ou revoir les empreintes et le découpage avant un nouvel audit.

```powershell
python -m venv .venv
. .\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python src/fetch_data.py
dvc repro
python src/quality.py
python src/register.py
```

Lancer le serveur dans le même dossier pour servir la version du registre local. Chaque démarrage résout puis épingle cette version.

```powershell
$env:MLFLOW_TRACKING_URI = 'sqlite:///.mlflow/tracking.db'
$env:IPC_MODEL_URI = 'models:/ipc-alimentaire@production'
python -m uvicorn api:app --app-dir src --host 127.0.0.1 --port 8765
```

Depuis un autre terminal, poursuivre avec `python src/smoke_api.py`. Swagger est disponible sur [127.0.0.1:8765/docs](http://127.0.0.1:8765/docs). Route `POST /predict`, exemple `{"ville":"Casablanca","mois_cible":"2026-08"}`. La réponse indique l'indice prévu, le mois de référence et le modèle servi. Avec le fichier figé actuel, le dernier mois prévisible est septembre 2026.

## Voir le pipeline et les expériences

```powershell
dvc dag
dvc status
python -m mlflow server --backend-store-uri sqlite:///.mlflow/tracking.db --host 127.0.0.1 --port 5005
```

Ouvrir [MLflow sur le port 5005](http://127.0.0.1:5005), puis l’expérience **IPC alimentaire Maroc** dans **Model training**. Les métriques de validation et de test figurent dans les runs. Le registre **ipc-alimentaire** affiche la version associée à l’alias `production`.

## Outils du cours

| Étape | Outil | Vérification |
|---|---|---|
| Données et baseline | Python | Contrôle des dates, 18 séries et 2 références |
| Suivi des expériences | MLflow | Métriques et paramètres par candidat |
| Versionnement et reproduction | Git, DVC | Sources par empreinte, 5 stages et verrou |
| Recherche automatique | FLAML | Validation chronologique, 18 essais maximum |
| Registre et service | MLflow, FastAPI | Alias production, validation des requêtes |
| Automatisation | Prefect, GitHub Actions | Exécution du DAG et seuil bloquant |
| Audit et explicabilité | SHAP, LIME | Contributions du challenger, Model Card |

`python src/flow_ipc.py` exécute la chaîne et lance l'enregistrement après validation. `python src/planifier.py` expose le déploiement du lundi à 06 h, fuseau Africa/Casablanca, tant que le processus Prefect reste actif. Pour voir les exécutions dans un serveur Prefect local, configurer `PREFECT_API_URL` vers son API avant de lancer ces scripts.

- [Model Card](MODEL_CARD.md)
- [Préparation et références](docs/02-donnees-et-references.md)
- [Déroulé de l’oral et Q&A](docs/03-demo-orale.md)
- [Étapes de travail](PROJECT_STEPS.md)
