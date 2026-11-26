"""Déploie le flow Prefect et attend les déclenchements."""
from prefect.schedules import Cron

from flow_ipc import pipeline


if __name__ == "__main__":
    pipeline.serve(name="revue-hebdomadaire", schedules=[
        Cron("0 6 * * 1", timezone="Africa/Casablanca"),
    ])
