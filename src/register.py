"""Archive les expériences et déploie l'alias seulement après le contrôle qualité."""
import os
from pathlib import Path

import joblib
import mlflow
import mlflow.sklearn
import numpy as np
from mlflow.models import infer_signature

from forecast import FEATURES, predict_level, read_json, supervised, write_json
from quality import check


TRACKING = "sqlite:///.mlflow/tracking.db"
MODEL = "ipc-alimentaire"
XAI = ("xai.json", "shap_global.png", "shap_casablanca.png", "lime_casablanca.html", "lime_casablanca.png")


def report(version, run_id, metrics, gating):
    write_json("reports/mlflow_release.json", {
        "modele": MODEL, "alias": "production", "version": version,
        "candidat": metrics["modele"], "run_id": run_id, "qualite": gating,
        "parite_modele_recharge": True,
    })


def register():
    gating = check()
    configured_uri = os.getenv("MLFLOW_TRACKING_URI")
    if not configured_uri:
        Path(".mlflow").mkdir(exist_ok=True)
    mlflow.set_tracking_uri(configured_uri or TRACKING)
    mlflow.set_experiment("IPC alimentaire Maroc")
    metrics = read_json("reports/model_metrics.json")
    challenger = metrics["challenger_selectionne_sur_validation"]
    client = mlflow.MlflowClient()
    try:
        active = client.get_model_version_by_alias(MODEL, "production")
    except mlflow.exceptions.MlflowException as error:
        if error.error_code != "RESOURCE_DOES_NOT_EXIST":
            raise
    else:
        if all(active.tags.get(key) == metrics[key] for key in ("sha256_modele", "sha256_csv", "sha256_challenger")):
            report(active.version, active.run_id, metrics, gating)
            print(f"Production déjà à jour, version {active.version}.")
            return
    for name, record in metrics["candidats"].items():
        if name == metrics["modele"]:
            continue
        with mlflow.start_run(run_name=name):
            mlflow.log_params({"candidat": name, **record["parametres"]})
            mlflow.set_tag("sha256_csv", metrics["sha256_csv"])
            mlflow.log_metrics({
                f"{split}_{key}": score
                for split in ("validation", "test") for key, score in record[split].items()
            })
            if name == challenger:
                mlflow.set_tag("sha256_challenger", metrics["sha256_challenger"])
                for file in XAI:
                    mlflow.log_artifact(f"reports/{file}", "explications_challenger")
    model = joblib.load("models/champion.joblib")
    frame = supervised("data/processed/ipc_alimentaire.csv")
    example = frame[FEATURES].head(3)
    champion = metrics["candidats"][metrics["modele"]]
    with mlflow.start_run(run_name=f"{metrics['modele']}-champion") as run:
        mlflow.set_tags({"release_role": "champion", "sha256_csv": metrics["sha256_csv"]})
        mlflow.log_params({"candidat": metrics["modele"], **champion["parametres"]})
        mlflow.log_metrics({
            f"{split}_{key}": score
            for split in ("validation", "test") for key, score in champion[split].items()
        })
        for file in ("model_metrics.json", "baselines.json", "casablanca_test.png"):
            mlflow.log_artifact(f"reports/{file}", "audit")
        if metrics["modele"] == challenger:
            for file in XAI:
                mlflow.log_artifact(f"reports/{file}", "explications_challenger")
        mlflow.log_artifact("MODEL_CARD.md", "audit")
        registry_model = mlflow.sklearn.log_model(
            model, name="ipc-variation", signature=infer_signature(example, model.predict(example)),
            input_example=example, serialization_format="skops",
            skops_trusted_types=["sklearn.tree._tree.Tree"],
            registered_model_name=MODEL,
        )
    version = str(registry_model.registered_model_version)
    loaded = mlflow.sklearn.load_model(f"models:/{MODEL}/{version}")
    np.testing.assert_allclose(predict_level(loaded, example), predict_level(model, example), atol=1e-8)
    client.set_model_version_tag(MODEL, version, "candidat", metrics["modele"])
    for key in ("sha256_modele", "sha256_csv", "sha256_challenger"):
        client.set_model_version_tag(MODEL, version, key, metrics[key])
    client.update_model_version(MODEL, version, description=Path("MODEL_CARD.md").read_text(encoding="utf-8"))
    client.set_registered_model_alias(MODEL, "production", version)
    report(version, run.info.run_id, metrics, gating)


if __name__ == "__main__":
    register()
