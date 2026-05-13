"""
Generate realistic fake ATE test log files for sample data.
Saves CSV and JSON files to data/sample_logs/.
"""

import os
import json
import random
import pandas as pd
from datetime import datetime, timedelta

SEED = 42
random.seed(SEED)

OUTPUT_DIR = os.path.join(os.path.dirname(__file__), "sample_logs")

BOARD_TYPES = ["TYPE_A", "TYPE_B", "TYPE_C"]
TEST_STEPS = ["continuity", "shorts", "functional", "boundary", "power"]
UNITS = {"continuity": "ohm", "shorts": "ohm", "functional": "V", "boundary": "V", "power": "V"}


def _make_measurement(test_step: str) -> float:
    if test_step in ("continuity", "shorts"):
        return round(random.uniform(0.0, 100.0), 4)
    return round(random.uniform(0.0, 5.0), 4)


def _make_result() -> str:
    return "FAIL" if random.random() < 0.20 else "PASS"


def _generate_lot(
    lot_id: str,
    num_rows: int,
    start_time: datetime,
) -> pd.DataFrame:
    rows = []
    current_time = start_time
    for i in range(num_rows):
        board_id = f"{lot_id}_B{i+1:03d}"
        board_type = random.choice(BOARD_TYPES)
        test_step = random.choice(TEST_STEPS)
        result = _make_result()
        measurement = _make_measurement(test_step)
        unit = UNITS[test_step]
        rows.append(
            {
                "board_id": board_id,
                "board_type": board_type,
                "test_step": test_step,
                "result": result,
                "measurement": measurement,
                "unit": unit,
                "timestamp": current_time.strftime("%Y-%m-%d %H:%M:%S"),
            }
        )
        current_time += timedelta(minutes=random.randint(1, 5))
    return pd.DataFrame(rows)


def main():
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    base = datetime(2026, 1, 2, 8, 0, 0)

    # Three CSV lots
    for idx, (lot_name, n_rows, offset_days) in enumerate(
        [("board_lot_001", 40, 0), ("board_lot_002", 35, 2), ("board_lot_003", 45, 5)]
    ):
        df = _generate_lot(lot_name, n_rows, base + timedelta(days=offset_days))
        path = os.path.join(OUTPUT_DIR, f"{lot_name}.csv")
        df.to_csv(path, index=False)
        print(f"Wrote {path}  ({len(df)} rows)")

    # One JSON lot
    lot_name = "board_lot_004"
    df = _generate_lot(lot_name, 30, base + timedelta(days=8))
    path = os.path.join(OUTPUT_DIR, f"{lot_name}.json")
    df.to_json(path, orient="records", indent=2)
    print(f"Wrote {path}  ({len(df)} rows)")


if __name__ == "__main__":
    main()
