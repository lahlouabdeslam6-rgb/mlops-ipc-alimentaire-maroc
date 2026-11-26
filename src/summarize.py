"""Produit une Model Card et un graphique à partir des seules mesures calculées."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path

from forecast import read_json


NAMES = {"derniere_valeur": "Dernière valeur", "ridge": "Régression Ridge", "flaml": "AutoML FLAML"}


def main():
    metrics = read_json("reports/model_metrics.json")
    xai = read_json("reports/xai.json")
    by_model = metrics["candidats"]
    challenger = metrics["challenger_selectionne_sur_validation"]
    service = metrics["modele"]
    local = xai["cas_local"]
    table = "\n".join(
        f"| {NAMES[name]} | {values['validation']['mae']:.3f} | {values['test']['mae']:.3f} |"
        for name, values in by_model.items()
    )
    text = f"""# Model Card - Prévision de l’IPC alimentaire marocain

**Usage prévu** — Démonstration de prévision à un mois et suivi des tendances par ville. L’unité est le point d’indice. La cible correspond à la division 01, base 100 en 2017.

**Données** — 2 088 observations mensuelles sur 18 villes, de janvier 2017 à août 2026. Les valeurs viennent du Haut-Commissariat au Plan. [Jeu de données HCP, licence ODbL](https://data.gov.ma/data/fr/dataset/data_i4166)

## Évaluation

Le modèle estime une variation en points, ajoutée au dernier IPC connu. Les entrées sont construites à partir des 13 mois précédant la cible et du mois calendaire. L’entraînement s’arrête en décembre 2023. La validation couvre 2024 et le test couvre janvier 2025 à août 2026. Chaque essai simule une prévision un mois à la fois, après publication de l’observation précédente.

| Candidat | MAE validation | MAE test |
|---|---:|---:|
{table}

Candidat sélectionné en validation : **{NAMES[challenger]}**. Modèle servi : **{NAMES[service]}**. Le déploiement garde la dernière valeur si le candidat choisi dégrade l’erreur sur le test. Les autres scores de test servent à l’analyse, sans choisir un autre modèle après observation de cette période.

## Explication

SHAP et LIME décrivent le candidat **{NAMES[challenger]}**. Pour {local['ville']} en {local['mois_cible']}, il prévoit **{local['prevision']:.3f}** et la valeur observée est **{local['reel']:.3f}**. Les contributions SHAP de cette prévision et les trois essais LIME sont consignés dans `reports/xai.json`. La règle de référence prévoit le dernier IPC connu.

## Limites

L’IPC est un agrégat et couvre le panier alimentaire. Les variables sont des indices passés et le calendrier. Les explications reflètent leur contribution au modèle, sans attribution causale aux prix, au climat ou aux fournisseurs. Les perturbations de SHAP et de LIME peuvent combiner des indices historiquement liés. Une mise en service opérationnelle requiert les dates réelles de publication et une évaluation sur de nouveaux mois.

## Traçabilité

- SHA-256 du CSV : `{metrics['sha256_csv']}`
- SHA-256 du modèle servi : `{metrics['sha256_modele']}`
- SHA-256 du candidat expliqué : `{metrics['sha256_challenger']}`
"""
    Path("MODEL_CARD.md").write_text(text, encoding="utf-8", newline="\n")
    data = pd.read_csv("reports/model_predictions.csv")
    city = data[data.ville == "Casablanca"]
    x = pd.to_datetime(city.mois)
    _, ax = plt.subplots(figsize=(10, 4.5))
    ax.plot(x, city.ipc_reel, color="#1d313e", label="Observé", linewidth=2)
    ax.plot(x, city[service], color="#177566", label=f"Servi · {NAMES[service]}")
    if challenger != service:
        ax.plot(x, city[challenger], color="#c66e37", linestyle="--", label=f"Candidat · {NAMES[challenger]}")
    ax.set(title="Casablanca · Prévisions à un mois sur la période de test", ylabel="IPC alimentaire (base 100 en 2017)")
    ax.grid(axis="y", alpha=0.22)
    ax.legend(frameon=False)
    plt.tight_layout()
    plt.savefig("reports/casablanca_test.png", dpi=150)
    plt.close()


if __name__ == "__main__":
    main()
