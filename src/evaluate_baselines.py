"""Evalue deux previsions de reference a un mois en ordre chronologique."""
import argparse
import csv
import json
import math
from collections import defaultdict
from datetime import date
from pathlib import Path
from statistics import mean


METHODS = {"derniere_valeur": 1, "meme_mois_annee_precedente": 12}


def load_series(source):
    series = defaultdict(dict)
    with source.open(encoding="utf-8", newline="") as handle:
        for row in csv.DictReader(handle):
            month = date.fromisoformat(row["mois"])
            key = 12 * month.year + month.month
            city = row["ville"]
            if key in series[city]:
                raise ValueError(f"Observation dupliquée : {city}, {month}")
            series[city][key] = (month, float(row["ipc_alimentaire"]))
    return series


def metrics(errors):
    return {
        "observations": len(errors),
        "mae": mean(abs(error) for error in errors),
        "rmse": math.sqrt(mean(error ** 2 for error in errors)),
        "biais_prediction_moins_reel": mean(errors),
    }


def evaluate(source, output, predictions, train_end, validation_end):
    series = load_series(source)
    by_split = {"validation": defaultdict(list), "test": defaultdict(list)}
    predictions.parent.mkdir(parents=True, exist_ok=True)
    with predictions.open("w", encoding="utf-8", newline="") as handle:
        fields = ["ville", "mois_cible", "partition", "ipc_reel", *METHODS]
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        for city, history in sorted(series.items()):
            for key, (month, observed) in sorted(history.items()):
                if month <= train_end:
                    continue
                split = "validation" if month <= validation_end else "test"
                if any(key - lag not in history for lag in METHODS.values()):
                    raise ValueError(f"Historique incomplet pour {city}, {month}")
                forecasts = {name: history[key - lag][1] for name, lag in METHODS.items()}
                writer.writerow({
                    "ville": city, "mois_cible": month.isoformat(), "partition": split,
                    "ipc_reel": observed, **forecasts,
                })
                for name, value in forecasts.items():
                    by_split[split][name].append(value - observed)
    report = {}
    for split, errors in by_split.items():
        if set(errors) != set(METHODS):
            raise ValueError(f"Partition vide : {split}")
        report[split] = {name: metrics(values) for name, values in errors.items()}
    report["reference_retenue_sur_validation"] = min(
        report["validation"], key=lambda name: report["validation"][name]["mae"]
    )
    report["unite"] = "points d'IPC"
    output.parent.mkdir(parents=True, exist_ok=True)
    output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path("data/processed/ipc_alimentaire.csv"))
    parser.add_argument("--output", type=Path, default=Path("reports/baselines.json"))
    parser.add_argument("--predictions", type=Path, default=Path("reports/baseline_predictions.csv"))
    parser.add_argument("--train-end", type=date.fromisoformat, default=date(2023, 12, 31))
    parser.add_argument("--validation-end", type=date.fromisoformat, default=date(2024, 12, 31))
    args = parser.parse_args()
    if args.train_end >= args.validation_end:
        parser.error("--train-end doit précéder --validation-end.")
    evaluate(args.source, args.output, args.predictions, args.train_end, args.validation_end)
