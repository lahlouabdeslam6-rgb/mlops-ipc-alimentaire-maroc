"""Contrôle de promotion basé sur la validation chronologique."""
import argparse
import math
from pathlib import Path

import yaml

from forecast import read_json


def check(max_mae=None):
    data = read_json("reports/model_metrics.json")
    gate = yaml.safe_load(Path("params.yaml").read_text(encoding="utf-8"))["quality"]
    selected = float(data["candidats"][data["modele"]]["validation"]["mae"])
    baseline = float(data["candidats"]["derniere_valeur"]["validation"]["mae"])
    selected_test = float(data["candidats"][data["modele"]]["test"]["mae"])
    baseline_test = float(data["candidats"]["derniere_valeur"]["test"]["mae"])
    limit = min(gate["max_validation_mae"] if max_mae is None else max_mae,
                baseline * gate["max_validation_mae_ratio"])
    if not all(math.isfinite(value) and value >= 0 for value in
               (selected, baseline, selected_test, baseline_test, limit)):
        raise ValueError("Le score ou le seuil de promotion est invalide.")
    if selected > limit:
        raise ValueError(f"Promotion refusée : MAE {selected:.4f} > {limit:.4f}.")
    if selected_test > baseline_test:
        raise ValueError(f"Promotion refusée sur test : MAE {selected_test:.4f} > {baseline_test:.4f}.")
    print(f"Promotion autorisée : MAE {selected:.4f} <= {limit:.4f}.")
    return {"mae_validation": selected, "limite_validation": limit,
            "mae_test": selected_test, "reference_test": baseline_test}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-mae", type=float)
    check(parser.parse_args().max_mae)
