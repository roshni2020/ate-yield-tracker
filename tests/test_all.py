"""
18 pytest test cases for ATE Yield Tracker.
"""

import os
import json
import sqlite3
import tempfile

import pandas as pd
import pytest

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _make_df(**overrides):
    """Return a minimal valid DataFrame for testing."""
    data = {
        "board_id":    ["B001", "B002", "B003", "B004", "B005"],
        "board_type":  ["TYPE_A", "TYPE_A", "TYPE_B", "TYPE_B", "TYPE_C"],
        "test_step":   ["continuity", "shorts", "functional", "boundary", "power"],
        "result":      ["PASS", "FAIL", "PASS", "FAIL", "PASS"],
        "measurement": [1.0, 2.0, 3.0, 4.0, 5.0],
        "unit":        ["ohm", "ohm", "V", "V", "V"],
        "timestamp":   pd.to_datetime(
            ["2026-01-02 08:00:00"] * 5
        ),
    }
    data.update(overrides)
    return pd.DataFrame(data)


# ---------------------------------------------------------------------------
# PARSER TESTS
# ---------------------------------------------------------------------------

def test_parse_csv_returns_dataframe(tmp_path):
    from src.parser import parse_csv
    df = _make_df()
    p = tmp_path / "test.csv"
    df.to_csv(p, index=False)
    result = parse_csv(str(p))
    assert isinstance(result, pd.DataFrame)


def test_parse_csv_correct_columns(tmp_path):
    from src.parser import parse_csv
    df = _make_df()
    p = tmp_path / "test.csv"
    df.to_csv(p, index=False)
    result = parse_csv(str(p))
    for col in ("board_id", "board_type", "test_step", "result", "timestamp"):
        assert col in result.columns


def test_parse_csv_missing_column_raises_ValueError(tmp_path):
    from src.parser import parse_csv
    df = _make_df().drop(columns=["result"])
    p = tmp_path / "bad.csv"
    df.to_csv(p, index=False)
    with pytest.raises(ValueError):
        parse_csv(str(p))


def test_parse_json_returns_dataframe(tmp_path):
    from src.parser import parse_json
    df = _make_df()
    p = tmp_path / "test.json"
    df.to_json(p, orient="records", indent=2)
    result = parse_json(str(p))
    assert isinstance(result, pd.DataFrame)


def test_load_all_logs_combines_multiple_files(tmp_path):
    from src.parser import load_all_logs
    df1 = _make_df()
    df2 = _make_df()
    (tmp_path / "lot1.csv").write_text(df1.to_csv(index=False))
    (tmp_path / "lot2.csv").write_text(df2.to_csv(index=False))
    result = load_all_logs(str(tmp_path))
    assert len(result) == len(df1) + len(df2)


# ---------------------------------------------------------------------------
# CLASSIFIER TESTS
# ---------------------------------------------------------------------------

def test_classify_pass_returns_none():
    from src.classifier import classify_failure
    row = pd.Series({"result": "PASS", "test_step": "continuity"})
    assert classify_failure(row) is None


def test_classify_continuity_fail_returns_open():
    from src.classifier import classify_failure
    row = pd.Series({"result": "FAIL", "test_step": "continuity"})
    assert classify_failure(row) == "open"


def test_classify_shorts_fail_returns_short():
    from src.classifier import classify_failure
    row = pd.Series({"result": "FAIL", "test_step": "shorts"})
    assert classify_failure(row) == "short"


def test_classify_functional_fail_returns_parametric():
    from src.classifier import classify_failure
    row = pd.Series({"result": "FAIL", "test_step": "functional"})
    assert classify_failure(row) == "parametric"


# ---------------------------------------------------------------------------
# YIELD ENGINE TESTS
# ---------------------------------------------------------------------------

def test_compute_yield_total_boards():
    from src.yield_engine import compute_yield
    df = _make_df()
    summary = compute_yield(df)
    assert summary["total_boards"] == 5


def test_compute_yield_pct_correct():
    from src.yield_engine import compute_yield
    df = _make_df()
    # 3 PASS out of 5 → 60.00%
    summary = compute_yield(df)
    assert summary["yield_pct"] == 60.00


def test_yield_by_board_type_returns_all_types():
    from src.yield_engine import yield_by_board_type
    df = _make_df()
    result = yield_by_board_type(df)
    for bt in ("TYPE_A", "TYPE_B", "TYPE_C"):
        assert bt in result.index


def test_failures_by_step_only_counts_fails():
    from src.yield_engine import failures_by_step
    from src.classifier import add_failure_class
    df = add_failure_class(_make_df())
    result = failures_by_step(df)
    # Only FAIL rows: B002 (shorts/short) and B004 (boundary/parametric)
    assert result["count"].sum() == 2


def test_defect_rank_sorted_descending():
    from src.yield_engine import defect_rank
    from src.classifier import add_failure_class
    df = add_failure_class(_make_df())
    result = defect_rank(df)
    counts = result["count"].tolist()
    assert counts == sorted(counts, reverse=True)


# ---------------------------------------------------------------------------
# DB TESTS
# ---------------------------------------------------------------------------

def test_init_db_creates_file(tmp_path, monkeypatch):
    import src.db as db_module
    db_path = str(tmp_path / "test.db")
    monkeypatch.setattr(db_module, "DB_PATH", db_path)
    db_module.init_db(db_path)
    assert os.path.exists(db_path)


def test_insert_records_correct_row_count(tmp_path, monkeypatch):
    import src.db as db_module
    from src.classifier import add_failure_class
    db_path = str(tmp_path / "test.db")
    monkeypatch.setattr(db_module, "DB_PATH", db_path)
    db_module.init_db(db_path)
    df = add_failure_class(_make_df())
    db_module.insert_records(df, db_path)
    with sqlite3.connect(db_path) as conn:
        count = conn.execute("SELECT COUNT(*) FROM test_records").fetchone()[0]
    assert count == len(df)


def test_query_failure_trend_returns_only_fails(tmp_path, monkeypatch):
    import src.db as db_module
    from src.classifier import add_failure_class
    db_path = str(tmp_path / "test.db")
    monkeypatch.setattr(db_module, "DB_PATH", db_path)
    db_module.init_db(db_path)
    df = add_failure_class(_make_df())
    db_module.insert_records(df, db_path)
    result = db_module.query_failure_trend(db_path=db_path)
    assert (result["result"] == "FAIL").all()


def test_query_failure_trend_filters_by_board_type(tmp_path, monkeypatch):
    import src.db as db_module
    from src.classifier import add_failure_class
    db_path = str(tmp_path / "test.db")
    monkeypatch.setattr(db_module, "DB_PATH", db_path)
    db_module.init_db(db_path)
    df = add_failure_class(_make_df())
    db_module.insert_records(df, db_path)
    result = db_module.query_failure_trend(board_type="TYPE_A", db_path=db_path)
    if not result.empty:
        assert (result["board_type"] == "TYPE_A").all()
