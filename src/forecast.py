"""Features communes à la prévision historique et à l'API."""
from pathlib import Path

import numpy as np
import pandas as pd


FEATURES = [
    "ipc_m1", "delta_m1", "delta_m3", "delta_m6", "delta_m12",
    "niveau_moyen_3", "mois_sin", "mois_cos",
]


def feature_row(history, target_month):
    if len(history) != 13:
        raise ValueError("Treize mois consécutifs sont nécessaires.")
    history = np.asarray(history, dtype=float)
    if not np.isfinite(history).all() or (history <= 0).any():
        raise ValueError("Les indices doivent être finis et strictement positifs.")
    angle = 2 * np.pi * (target_month - 1) / 12
    return {
        "ipc_m1": history[-1],
        "delta_m1": history[-1] - history[-2],
        "delta_m3": history[-1] - history[-4],
        "delta_m6": history[-1] - history[-7],
        "delta_m12": history[-12] - history[-13],
        "niveau_moyen_3": history[-3:].mean() - history[-1],
        "mois_sin": np.sin(angle),
        "mois_cos": np.cos(angle),
    }


def supervised(path):
    source = pd.read_csv(path, parse_dates=["mois"]).sort_values(["ville", "mois"])
    rows = []
    for city, observations in source.groupby("ville", sort=True):
        period = pd.PeriodIndex(observations["mois"], freq="M")
        if not period.equals(pd.period_range(period[0], period[-1], freq="M")):
            raise ValueError(f"Série discontinue ou dupliquée : {city}")
        values = observations["ipc_alimentaire"].to_numpy()
        for i in range(13, len(values)):
            rows.append({
                "ville": city, "mois": str(period[i]),
                "ipc_reel": values[i], "variation": values[i] - values[i-1],
                **feature_row(values[i-13:i], period[i].month),
            })
    return pd.DataFrame(rows)


def predict_level(model, features):
    return features["ipc_m1"].to_numpy() + model.predict(features[FEATURES])


def read_json(path):
    import json
    return json.loads(Path(path).read_text(encoding="utf-8"))


def write_json(path, obj):
    import json
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, ensure_ascii=False) + "\n", encoding="utf-8", newline="\n")
