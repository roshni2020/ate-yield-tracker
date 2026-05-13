"""
ATE Yield Tracker — full pipeline entry point.
"""

import os
import sys

# Allow running from the project root without installing the package
sys.path.insert(0, os.path.dirname(__file__))

from src.parser import load_all_logs
from src.classifier import add_failure_class
from src.yield_engine import compute_yield, yield_by_board_type, failures_by_step, defect_rank
from src.db import init_db, insert_records
from src.report import generate_report

LOG_FOLDER = os.path.join(os.path.dirname(__file__), "data", "sample_logs")


def main():
    print("Loading ATE logs...")
    df = load_all_logs(LOG_FOLDER)

    print("Classifying failures...")
    df = add_failure_class(df)

    print("Computing yield KPIs...")
    summary    = compute_yield(df)
    by_type    = yield_by_board_type(df)
    by_step    = failures_by_step(df)
    rank       = defect_rank(df)

    print("\n--- Overall Yield Summary ---")
    print(f"  Total Boards : {summary['total_boards']}")
    print(f"  Passed       : {summary['passed']}")
    print(f"  Failed       : {summary['failed']}")
    print(f"  Yield        : {summary['yield_pct']:.2f}%")

    print("\n--- Defect Rank ---")
    print(rank.to_string(index=False))
    print()

    print("Logging to SQLite traceability store...")
    init_db()
    insert_records(df)

    print("Generating PDF report...")
    generate_report(summary, by_type, by_step, rank)

    print("Done. See output/yield_report.pdf")


if __name__ == "__main__":
    main()
