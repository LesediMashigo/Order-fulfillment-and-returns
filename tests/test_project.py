import csv
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
PROJECT = ROOT / "retail-fulfillment-returns"


def run(*args):
    subprocess.run([sys.executable, *args], cwd=PROJECT, check=True)


def test_pipeline_outputs_are_consistent():
    run("scripts/generate_data.py")
    run("scripts/clean.py")
    run("scripts/analysis.py")
    run("scripts/build_dashboard.py")

    clean = PROJECT / "data" / "clean"
    with (clean / "orders_clean.csv").open(newline="", encoding="utf-8") as handle:
        orders = list(csv.DictReader(handle))
    assert len(orders) == 488

    summary = json.loads((PROJECT / "analysis_summary.json").read_text(encoding="utf-8"))
    assert summary["completed_orders"] == 461
    assert summary["orders"] == 488
    assert summary["inventory"]["out_of_stock"] == 6
    assert "__DATA__" not in (PROJECT / "dashboard" / "index.html").read_text(encoding="utf-8")


def test_sql_runs():
    run("scripts/run_sql.py")
