import pandas as pd
import pytest

from glitch_hunter import detector
from glitch_hunter.faults import FAULT_CHAINS, generate_fault
from glitch_hunter.simulator import generate_normal


@pytest.fixture(scope="module")
def bundle():
    return detector.train(generate_normal(seed=42), generate_normal(seed=100))


def test_persistence_needs_five_samples():
    flags = pd.Series([True] * 4 + [False] + [True] * 5)
    assert detector.persistent(flags).tolist() == [False] * 9 + [True]


def test_few_flags_on_unseen_normal_data(bundle):
    scores = detector.anomaly_scores(bundle["model"], generate_normal(3600, seed=200))
    assert (scores > bundle["threshold"]).mean() < 0.03


@pytest.mark.parametrize("fault", FAULT_CHAINS)
def test_detects_fault(bundle, fault):
    df, truth = generate_fault(fault)
    start = pd.Timestamp(truth["first_onset"])
    assert detector.detect(bundle, df)[df["timestamp"] >= start].any()


def test_saved_model_gives_same_result(bundle, tmp_path):
    df, _ = generate_fault()
    path = tmp_path / "model.joblib"
    detector.save(bundle, path)
    assert detector.detect(detector.load(path), df).equals(detector.detect(bundle, df))