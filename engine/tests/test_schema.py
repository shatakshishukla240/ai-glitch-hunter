import pandas as pd
import pytest

from glitch_hunter.schema import REQUIRED_COLUMNS, Deviation


def at(time):
    return pd.Timestamp(f"2026-01-15 {time}")


def test_required_columns():
    assert len(REQUIRED_COLUMNS) == 7


def test_lead_time():
    deviation = Deviation("speed", at("12:04:24"), at("12:04:28"))
    assert deviation.lead_time_seconds(at("12:04:38")) == 14


def test_confirmation_before_onset_is_rejected():
    with pytest.raises(ValueError):
        Deviation("speed", at("12:04:24"), at("12:04:20"))