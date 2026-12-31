import pandas as pd
import pytest

from glitch_hunter.faults import FAULT_CHAINS, generate_fault
from glitch_hunter.loader import find_incident_time, load_csv
from glitch_hunter.simulator import generate_normal


@pytest.mark.parametrize("fault", FAULT_CHAINS)
def test_fault_data_passes_loader(fault, tmp_path):
    df, truth = generate_fault(fault)
    path = tmp_path / "fault.csv"
    df.to_csv(path, index=False)
    incident = find_incident_time(load_csv(path))
    assert incident == pd.Timestamp(truth["incident_time"])


@pytest.mark.parametrize("fault", FAULT_CHAINS)
def test_signals_change_when_truth_says(fault):
    df, truth = generate_fault(fault)
    clean = generate_normal(len(df), seed=7)
    for step in truth["chain"]:
        signal = step["signal"]
        changed = (df[signal] - clean[signal]).abs() > 0.001
        first = df.loc[changed, "timestamp"].iloc[0]
        assert first == pd.Timestamp(step["onset"])


def test_blip_lasts_two_samples():
    df, _ = generate_fault()
    clean = generate_normal(len(df), seed=7)
    assert ((df["pressure"] - clean["pressure"]).abs() > 1).sum() == 2


def test_unknown_fault_is_rejected():
    with pytest.raises(ValueError):
        generate_fault("fire")