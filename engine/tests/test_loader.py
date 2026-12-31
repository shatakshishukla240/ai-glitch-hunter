from pathlib import Path

import pandas as pd
import pytest

from glitch_hunter.loader import DataValidationError, find_incident_time, load_csv

SAMPLE = Path(__file__).parents[1] / "data" / "sample.csv"


def assert_rejected(df, tmp_path, message):
    path = tmp_path / "bad.csv"
    df.to_csv(path, index=False)
    with pytest.raises(DataValidationError, match=message):
        load_csv(path)


def test_loads_sample():
    assert load_csv(SAMPLE).shape == (10, 7)


def test_finds_incident_time():
    expected = pd.Timestamp("2026-01-15 12:04:09")
    assert find_incident_time(load_csv(SAMPLE)) == expected


def test_rejects_missing_column(tmp_path):
    df = pd.read_csv(SAMPLE).drop(columns="speed")
    assert_rejected(df, tmp_path, "Missing columns")


def test_rejects_missing_value(tmp_path):
    df = pd.read_csv(SAMPLE)
    df.loc[2, "current"] = None
    assert_rejected(df, tmp_path, "current")


def test_rejects_time_gap(tmp_path):
    df = pd.read_csv(SAMPLE).drop(index=3)
    assert_rejected(df, tmp_path, "one second apart")