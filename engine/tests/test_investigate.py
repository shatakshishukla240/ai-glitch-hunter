import pytest

from glitch_hunter.events import build_timeline
from glitch_hunter.faults import generate_fault
from glitch_hunter.investigate import evidence_level, rank_candidates
from glitch_hunter.loader import find_incident_time
from glitch_hunter.signals import fit_baseline
from glitch_hunter.simulator import generate_normal


@pytest.mark.parametrize(
    "fault, level", [("conveyor", "moderate"), ("motor", "strong")]
)
def test_ranks_true_initiator_first(fault, level):
    df, truth = generate_fault(fault)
    events = build_timeline(fit_baseline(generate_normal(seed=42)), df)
    candidates = rank_candidates(events, find_incident_time(df))

    assert candidates[0]["event"].signal == truth["first_signal"]
    assert evidence_level(candidates) == level


def test_no_events_means_insufficient():
    assert evidence_level([]) == "insufficient"