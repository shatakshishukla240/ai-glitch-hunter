import pandas as pd

from glitch_hunter.events import build_timeline
from glitch_hunter.faults import generate_fault
from glitch_hunter.signals import fit_baseline
from glitch_hunter.simulator import generate_normal


def test_conveyor_timeline():
    baseline = fit_baseline(generate_normal(seed=42))
    df, truth = generate_fault("conveyor")
    events = build_timeline(baseline, df)

    assert [e.signal for e in events] == ["speed", "vibration"]
    assert [e.direction for e in events] == ["fell", "rose"]
    assert all(e.time < pd.Timestamp(truth["incident_time"]) for e in events)


def test_normal_data_has_no_events():
    baseline = fit_baseline(generate_normal(seed=42))
    assert build_timeline(baseline, generate_normal(seed=200)) == []