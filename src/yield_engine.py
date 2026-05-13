"""
Yield KPI computation from classified ATE test records.
"""

import pandas as pd


def compute_yield(df: pd.DataFrame) -> dict:
    total = len(df)
    passed = int((df["result"] == "PASS").sum())
    failed = total - passed
    yield_pct = round((passed / total) * 100, 2) if total > 0 else 0.0
    return {
        "total_boards": total,
        "passed": passed,
        "failed": failed,
        "yield_pct": yield_pct,
    }


def yield_by_board_type(df: pd.DataFrame) -> pd.DataFrame:
    groups = []
    for board_type, group in df.groupby("board_type"):
        kpis = compute_yield(group)
        kpis["board_type"] = board_type
        groups.append(kpis)
    result = pd.DataFrame(groups).set_index("board_type")
    return result[["total_boards", "passed", "failed", "yield_pct"]]


def failures_by_step(df: pd.DataFrame) -> pd.DataFrame:
    fail_df = df[df["result"] == "FAIL"].copy()
    grouped = (
        fail_df.groupby(["test_step", "failure_class"])
        .size()
        .reset_index(name="count")
        .sort_values("count", ascending=False)
        .reset_index(drop=True)
    )
    return grouped


def defect_rank(df: pd.DataFrame) -> pd.DataFrame:
    fail_df = df[df["result"] == "FAIL"].copy()
    grouped = (
        fail_df.groupby("failure_class")
        .size()
        .reset_index(name="count")
        .sort_values("count", ascending=False)
        .reset_index(drop=True)
    )
    return grouped
