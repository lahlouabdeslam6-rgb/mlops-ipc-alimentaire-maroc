"""Vérifie le serveur HTTP sur une prévision déjà évaluée."""
import argparse
import csv
import json
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

from forecast import read_json, write_json


def request(base, route, payload=None):
    req = Request(base + route, data=json.dumps(payload).encode() if payload else None,
                  headers={"Content-Type": "application/json"})
    try:
        with urlopen(req, timeout=10) as result:
            return result.status, json.load(result)
    except HTTPError as error:
        return error.code, json.load(error)


def verify(base):
    status, health = request(base, "/health")
    assert status == 200 and health["status"] == "ok"
    status, cities = request(base, "/villes")
    assert status == 200 and len(cities["villes"]) == 18
    metrics = read_json("reports/model_metrics.json")
    with Path("reports/model_predictions.csv").open(encoding="utf-8", newline="") as handle:
        rows = [r for r in csv.DictReader(handle) if r["ville"] == "Casablanca"]
    last = rows[-1]
    status, result = request(base, "/predict", {"ville": "Casablanca", "mois_cible": last["mois"]})
    assert status == 200 and result["modele"] == metrics["modele"]
    assert abs(result["ipc_prevu"] - float(last[metrics["modele"]])) < 0.0001
    assert request(base, "/predict", {"ville": "Mars", "mois_cible": last["mois"]})[0] == 404
    assert request(base, "/predict", {"ville": "Casablanca", "mois_cible": "2099-01"})[0] == 422
    assert request(base, "/predict", {"ville": "Casablanca", "mois_cible": "2026-13"})[0] == 422
    proof = {"health": health, "prevision_verifiee": result,
             "ville_inconnue": 404, "historique_manquant": 422, "mois_invalide": 422}
    print(json.dumps(proof, ensure_ascii=False, indent=2))
    return proof


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--url", default="http://127.0.0.1:8765")
    parser.add_argument("--output")
    args = parser.parse_args()
    proof = verify(args.url)
    if args.output:
        write_json(args.output, proof)
