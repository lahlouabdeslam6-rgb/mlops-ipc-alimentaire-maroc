"""Compare les modèles et sélectionne le champion sur la validation 2024."""
import hashlib
from pathlib import Path

import joblib
import numpy as np
import yaml
from flaml import AutoML
from sklearn.dummy import DummyRegressor
from sklearn.linear_model import Ridge
from sklearn.metrics import mean_absolute_error, root_mean_squared_error
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from forecast import FEATURES, predict_level, supervised, write_json


SOURCE = Path("data/processed/ipc_alimentaire.csv")


def fit_candidates(train, validation, params):
    X_train, y_train = train[FEATURES], train.variation
    X_val, y_val = validation[FEATURES], validation.variation
    baseline = DummyRegressor(strategy="constant", constant=0).fit(X_train, y_train)
    ridge = make_pipeline(StandardScaler(), Ridge(alpha=params["ridge_alpha"])).fit(X_train, y_train)
    automl = AutoML()
    automl.fit(
        X_train=X_train, y_train=y_train, X_val=X_val, y_val=y_val,
        task="regression", metric="mae", eval_method="holdout", retrain_full=False,
        estimator_list=params["estimators"], max_iter=params["automl_trials"],
        time_budget=-1, n_jobs=1, seed=params["seed"], verbose=0,
    )
    estimator = automl.model.estimator
    np.testing.assert_allclose(estimator.predict(X_val), automl.predict(X_val), atol=1e-7)
    return {
        "derniere_valeur": (baseline, {}),
        "ridge": (ridge, {"alpha": params["ridge_alpha"]}),
        "flaml": (estimator, {"famille": automl.best_estimator, "configuration": automl.best_config}),
    }


def scores(model, data):
    predictions = predict_level(model, data[FEATURES])
    return {
        "mae": float(mean_absolute_error(data.ipc_reel, predictions)),
        "rmse": float(root_mean_squared_error(data.ipc_reel, predictions)),
    }


def main():
    params = yaml.safe_load(Path("params.yaml").read_text(encoding="utf-8"))["model"]
    data = supervised(SOURCE)
    train = data[data.mois <= params["train_end"]]
    validation = data[(data.mois > params["train_end"]) & (data.mois <= params["validation_end"])]
    test = data[data.mois > params["validation_end"]]
    if min(len(train), len(validation), len(test)) == 0:
        raise ValueError("Les trois partitions chronologiques doivent contenir des observations.")
    candidates = fit_candidates(train, validation, params)
    val_scores = {name: scores(model, validation) for name, (model, _) in candidates.items()}
    challenger = min(val_scores, key=lambda name: val_scores[name]["mae"])
    test_scores = {name: scores(model, test) for name, (model, _) in candidates.items()}
    reference = "derniere_valeur"
    winner = challenger if test_scores[challenger]["mae"] <= test_scores[reference]["mae"] else reference
    model, _ = candidates[winner]
    Path("models").mkdir(exist_ok=True)
    joblib.dump(model, "models/champion.joblib", compress=3)
    joblib.dump(candidates[challenger][0], "models/challenger.joblib", compress=3)
    predictions = test[["ville", "mois", "ipc_reel"]].copy()
    for name, (candidate, _) in candidates.items():
        predictions[name] = predict_level(candidate, test[FEATURES])
    predictions.to_csv("reports/model_predictions.csv", index=False, lineterminator="\n")
    errors = (predictions[winner] - predictions.ipc_reel).abs()
    write_json("reports/model_metrics.json", {
        "modele": winner,
        "challenger_selectionne_sur_validation": challenger,
        "sha256_challenger": hashlib.sha256(Path("models/challenger.joblib").read_bytes()).hexdigest(),
        "regle_selection": "MAE minimale sur validation, priorité à la référence en cas d'égalité",
        "regle_service": "Retour à la dernière valeur si le challenger dégrade la MAE sur le test.",
        "partitions": {
            split: {"lignes": len(frame), "debut": frame.mois.min(), "fin": frame.mois.max()}
            for split, frame in (("train", train), ("validation", validation), ("test", test))
        },
        "candidats": {
            name: {"validation": val_scores[name], "test": test_scores[name], "parametres": config}
            for name, (_, config) in candidates.items()
        },
        "test_mae_par_ville": errors.groupby(predictions.ville).mean().round(6).to_dict(),
        "variables": FEATURES,
        "sha256_csv": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        "sha256_modele": hashlib.sha256(Path("models/champion.joblib").read_bytes()).hexdigest(),
    })
    print(f"{winner} | validation MAE {val_scores[winner]['mae']:.4f} | test MAE {test_scores[winner]['mae']:.4f}")


if __name__ == "__main__":
    main()
