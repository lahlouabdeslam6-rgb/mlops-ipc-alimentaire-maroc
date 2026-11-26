"""Orchestre les calculs, le contrôle qualité et le registre."""
import subprocess
import sys
from pathlib import Path

from prefect import flow, get_run_logger, task
from prefect.cache_policies import NO_CACHE

from quality import check
from register import register


ROOT = Path(__file__).resolve().parents[1]


@task(retries=1, retry_delay_seconds=5, cache_policy=NO_CACHE)
def reproduce():
    completed = subprocess.run(
        [sys.executable, "-m", "dvc", "repro"], cwd=ROOT, check=True,
        capture_output=True, encoding="utf-8", errors="replace",
    )
    get_run_logger().info(completed.stdout)


@task(cache_policy=NO_CACHE)
def validate(max_mae):
    return check(max_mae=max_mae)


@task(cache_policy=NO_CACHE)
def publish():
    register()


@flow(name="ipc-alimentaire-maroc", log_prints=True)
def pipeline(promote=True, max_mae=None):
    reproduce()
    validation = validate(max_mae)
    if promote:
        publish()
    return validation


if __name__ == "__main__":
    pipeline()
