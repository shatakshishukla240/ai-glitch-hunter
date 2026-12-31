import pandas as pd
import pytest

from glitch_hunter.faults import FAULT_CHAINS, generate_fault
from glitch_hunter.signals import find_deviations, fit_baseline
from glitch_hunter.simulator import generate_normal


@pytest.fixture(scope="module")
def baseline():
    return fit_baseline(generate_normal(seed=42))


@pytest.mark.parametrize("fault", FAULT_CHAINS)
def test_finds_true_first_signal(baseline, fault):
    df, truth = generate_fault(fault)
    first = find_deviations(baseline, df)[0]
    error = (first.onset - pd.Timestamp(truth["first_onset"])).total_seconds()

    assert first.signal == truth["first_signal"]
    assert 0 <= error <= 5


def test_ignores_short_blip(baseline):
    df, _ = generate_fault()
    signals = [d.signal for d in find_deviations(baseline, df)]
    assert "pressure" not in signals