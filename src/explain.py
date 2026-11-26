"""Calcule SHAP et LIME pour le modèle effectivement choisi."""
import math

import joblib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import shap
from lime.lime_tabular import LimeTabularExplainer

from forecast import FEATURES, predict_level, read_json, supervised, write_json


def main():
    data = supervised("data/processed/ipc_alimentaire.csv")
    metrics = read_json("reports/model_metrics.json")
    train = data[data.mois <= metrics["partitions"]["train"]["fin"]]
    test = data[data.mois > metrics["partitions"]["validation"]["fin"]]
    model = joblib.load("models/challenger.joblib")

    def predict(values):
        return predict_level(model, pd.DataFrame(values, columns=FEATURES))

    background = train[FEATURES].sample(50, random_state=42)
    explanation_set = test.sample(64, random_state=42)
    example = test[test.ville == "Casablanca"].iloc[[-1]]
    explainer = shap.Explainer(predict, background, algorithm="permutation", seed=42)
    global_values = explainer(explanation_set[FEATURES], max_evals=51, silent=True)
    local_values = explainer(example[FEATURES], max_evals=51, silent=True)[0]
    values = local_values.values
    expected = float(local_values.base_values)
    prediction = float(predict(example[FEATURES])[0])
    if not math.isclose(expected + sum(values), prediction, abs_tol=1e-6):
        raise ValueError("Les contributions SHAP ne reconstruisent pas la prévision.")
    for name, plot in (
        ("shap_global", lambda: shap.plots.bar(global_values, show=False)),
        ("shap_casablanca", lambda: shap.plots.waterfall(local_values, show=False)),
    ):
        plot()
        plt.savefig(f"reports/{name}.png", bbox_inches="tight", dpi=140)
        plt.close("all")
    lime_runs = []
    for seed in (0, 1, 2):
        lime = LimeTabularExplainer(
            train[FEATURES].to_numpy(), feature_names=FEATURES, mode="regression", random_state=seed,
        )
        explanation = lime.explain_instance(
            example[FEATURES].iloc[0].to_numpy(), predict, num_features=len(FEATURES), num_samples=1000,
        )
        lime_runs.append({"seed": seed, "r2_local": float(explanation.score), "regles": explanation.as_list()})
        if seed == 0:
            explanation.save_to_file("reports/lime_casablanca.html")
            fig = explanation.as_pyplot_figure()
            fig.tight_layout()
            fig.savefig("reports/lime_casablanca.png", dpi=140, bbox_inches="tight")
            plt.close(fig)
    write_json("reports/xai.json", {
        "modele_explique_shap_et_lime": metrics["challenger_selectionne_sur_validation"],
        "sha256_challenger": metrics["sha256_challenger"],
        "modele_servi": metrics["modele"],
        "explication_reference": "La prévision reprend l'IPC observé au mois précédent.",
        "shap_global": dict(zip(FEATURES, np.abs(global_values.values).mean(axis=0).tolist())),
        "cas_local": {
            "ville": str(example.ville.iloc[0]), "mois_cible": str(example.mois.iloc[0]),
            "reel": float(example.ipc_reel.iloc[0]), "prevision": prediction, "base_shap": expected,
            "contributions_shap": dict(zip(FEATURES, values.tolist())), "lime": lime_runs,
        },
    })


if __name__ == "__main__":
    main()
