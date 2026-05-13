"""
ATE log ingestion: parse CSV and JSON test log files into DataFrames.
"""

import os
import glob
import pandas as pd

REQUIRED_COLUMNS = {"board_id", "board_type", "test_step", "result", "timestamp"}


def _validate_and_coerce(df: pd.DataFrame, source: str) -> pd.DataFrame:
    missing = REQUIRED_COLUMNS - set(df.columns)
    if missing:
        raise ValueError(f"{source}: missing required columns: {sorted(missing)}")
    df["timestamp"] = pd.to_datetime(df["timestamp"])
    return df


def parse_csv(filepath: str) -> pd.DataFrame:
    df = pd.read_csv(filepath)
    return _validate_and_coerce(df, filepath)


def parse_json(filepath: str) -> pd.DataFrame:
    df = pd.read_json(filepath, orient="records")
    return _validate_and_coerce(df, filepath)


def load_all_logs(folder: str) -> pd.DataFrame:
    csv_files = glob.glob(os.path.join(folder, "*.csv"))
    json_files = glob.glob(os.path.join(folder, "*.json"))
    all_files = csv_files + json_files

    if not all_files:
        raise FileNotFoundError(f"No CSV or JSON log files found in: {folder}")

    frames = []
    for path in sorted(all_files):
        if path.endswith(".csv"):
            frames.append(parse_csv(path))
        else:
            frames.append(parse_json(path))

    return pd.concat(frames, ignore_index=True)
