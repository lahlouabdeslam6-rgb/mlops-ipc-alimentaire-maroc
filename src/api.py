"""API locale de prévisions ville-mois à partir du modèle validé."""
import hashlib
import os
from contextlib import asynccontextmanager
from pathlib import Path

import joblib
import mlflow
import mlflow.sklearn
import pandas as pd
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from forecast import FEATURES, feature_row, predict_level, read_json


ROOT = Path(__file__).resolve().parents[1]


@asynccontextmanager
async def lifespan(app):
    model_uri = os.environ.get("IPC_MODEL_URI")
    if model_uri:
        if model_uri != "models:/ipc-alimentaire@production":
            raise ValueError("IPC_MODEL_URI doit désigner l'alias production de ipc-alimentaire.")
        client = mlflow.MlflowClient()
        version = client.get_model_version_by_alias("ipc-alimentaire", "production")
        app.state.model = mlflow.sklearn.load_model(f"models:/ipc-alimentaire/{version.version}")
        app.state.name = version.tags["candidat"]
        app.state.version = version.version
    else:
        model_file = ROOT / "models/champion.joblib"
        metrics = read_json(ROOT / "reports/model_metrics.json")
        digest = hashlib.sha256(model_file.read_bytes()).hexdigest()
        if metrics["sha256_modele"] != digest:
            raise ValueError("Le modèle local ne correspond pas au fichier de métriques.")
        app.state.model = joblib.load(model_file)
        app.state.name = metrics["modele"]
        app.state.version = digest[:12]
    source_path = ROOT / "data/processed/ipc_alimentaire.csv"
    expected_data = version.tags["sha256_csv"] if model_uri else metrics["sha256_csv"]
    if hashlib.sha256(source_path.read_bytes()).hexdigest() != expected_data:
        raise ValueError("L'historique doit correspondre au modèle validé.")
    source = pd.read_csv(source_path, encoding="utf-8")
    app.state.histories = {
        city.casefold(): (city, data.set_index("mois").ipc_alimentaire)
        for city, data in source.groupby("ville")
    }
    yield


app = FastAPI(title="Prévisions IPC alimentaire Maroc", version="1.0.0", lifespan=lifespan)


class ForecastRequest(BaseModel):
    ville: str = Field(min_length=1, max_length=60)
    mois_cible: str = Field(pattern=r"^[1-9]\d{3}-(0[1-9]|1[0-2])$")


@app.get("/health")
def health():
    return {"status": "ok", "modele": app.state.name, "version": app.state.version}


@app.get("/villes")
def cities():
    return {"villes": sorted(city for city, _ in app.state.histories.values())}


@app.post("/predict")
def predict(request: ForecastRequest):
    search = request.ville.strip().casefold()
    if search not in app.state.histories:
        raise HTTPException(status_code=404, detail="Ville absente du jeu de données.")
    city, series = app.state.histories[search]
    target = pd.Period(request.mois_cible, freq="M")
    months = [f"{month}-01" for month in pd.period_range(target - 13, target - 1, freq="M")]
    if not set(months).issubset(series.index):
        raise HTTPException(status_code=422, detail="Treize mois d'historique jusqu'au mois précédent sont requis.")
    values = series.loc[months].tolist()
    features = pd.DataFrame([feature_row(values, target.month)], columns=FEATURES)
    forecast = float(predict_level(app.state.model, features)[0])
    return {
        "ville": city, "mois_cible": str(target), "dernier_mois_observe": str(target - 1),
        "ipc_prevu": round(forecast, 4), "ipc_dernier_mois": values[-1],
        "variation_prevue_points": round(forecast - values[-1], 4),
        "modele": app.state.name, "version": app.state.version,
    }
