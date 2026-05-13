"""
Failure mode classification for ATE test records.
"""

import pandas as pd

FAILURE_MAP = {
    "continuity": "open",
    "shorts": "short",
    "functional": "parametric",
    "boundary": "parametric",
    "power": "parametric",
}


def classify_failure(row) -> str | None:
    if row["result"] == "PASS":
        return None
    return FAILURE_MAP.get(row["test_step"], "unknown")


def add_failure_class(df: pd.DataFrame) -> pd.DataFrame:
    df = df.copy()
    df["failure_class"] = df.apply(classify_failure, axis=1)
    return df
