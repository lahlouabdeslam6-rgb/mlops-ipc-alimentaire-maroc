"""Transforme la division alimentaire du classeur HCP en series ville-mois."""
import argparse
import csv
import json
import math
import re
import unicodedata
from datetime import date
from pathlib import Path
from warnings import filterwarnings

from openpyxl import load_workbook


def normalize(text):
    return "".join(
        c for c in unicodedata.normalize("NFD", str(text).strip().lower())
        if unicodedata.category(c) != "Mn"
    )


def parse_month(value):
    if isinstance(value, date):
        return date(value.year, value.month, 1)
    match = re.fullmatch(r"([a-z]+)\.?[-\s]+(\d{4})", normalize(value))
    if not match:
        raise ValueError(f"Date mensuelle HCP illisible : {value!r}")
    prefixes = ("jan", "fev", "mar", "avr", "mai", "juin", "juil", "aou", "sep", "oct", "nov", "dec")
    month = next((i for i, prefix in enumerate(prefixes, 1) if match[1].startswith(prefix)), None)
    if month is None:
        raise ValueError(f"Mois HCP inconnu : {value!r}")
    return date(int(match[2]), month, 1)


def month_number(month):
    return 12 * month.year + month.month


def prepare(source, destination, audit):
    filterwarnings("ignore", message="Workbook contains no default style", module="openpyxl")
    workbook = load_workbook(source, read_only=True, data_only=True)
    try:
        rows = iter(workbook["Data"].values)
        next(rows)  # Le titre précède l'en-tête.
        header = next(rows)
        if tuple(map(normalize, header[:2])) != ("villes", "divisions et groupes de produits"):
            raise ValueError("En-tête inattendu dans l'onglet Data.")
        months = [parse_month(value) for value in header[2:]]
        positions = sorted(month_number(month) for month in months)
        if not positions or positions != list(range(positions[0], positions[-1] + 1)):
            raise ValueError("L'en-tête doit contenir une seule colonne par mois, sans interruption.")
        cities = {}
        for city, division, *values in rows:
            if not isinstance(division, str) or not division.strip().startswith("(01)"):
                continue
            if not isinstance(city, str) or not city.strip():
                raise ValueError("Ville manquante dans la division (01).")
            city = city.strip()
            city_key = normalize(city)
            if city_key == "national":
                continue
            if city_key in cities:
                raise ValueError(f"Série dupliquée : {city}")
            if len(values) != len(months):
                raise ValueError(f"Nombre de valeurs inattendu : {city}")
            if any(type(v) not in (int, float) or not math.isfinite(v) or v <= 0 for v in values):
                raise ValueError(f"Valeur IPC manquante ou invalide : {city}")
            cities[city_key] = (city, values)
    finally:
        workbook.close()

    if not cities:
        raise ValueError("Aucune ville trouvée pour la division (01).")
    index = sorted(range(len(months)), key=months.__getitem__)
    destination.parent.mkdir(parents=True, exist_ok=True)
    with destination.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle, lineterminator="\n")
        writer.writerow(["ville", "mois", "ipc_alimentaire"])
        for city, values in sorted(cities.values()):
            writer.writerows((city, months[i].isoformat(), values[i]) for i in index)
    summary = {
        "division": "01 - Produits alimentaires et boissons non alcoolisées",
        "base": 2017,
        "villes": len(cities),
        "mois_par_ville": len(months),
        "observations": len(cities) * len(months),
        "premier_mois": min(months).isoformat(),
        "dernier_mois": max(months).isoformat(),
    }
    audit.parent.mkdir(parents=True, exist_ok=True)
    audit.write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"{summary['observations']} observations valides sur {summary['villes']} villes.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", type=Path, default=Path("data/raw/I_I4166_data.xlsx"))
    parser.add_argument("--output", type=Path, default=Path("data/processed/ipc_alimentaire.csv"))
    parser.add_argument("--audit", type=Path, default=Path("reports/data_quality.json"))
    args = parser.parse_args()
    prepare(args.source, args.output, args.audit)
