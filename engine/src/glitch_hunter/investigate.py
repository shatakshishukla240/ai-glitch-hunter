"""Rank candidate precursors and explain the incident."""

import sys

import pandas as pd

from glitch_hunter import detector
from glitch_hunter.events import build_timeline
from glitch_hunter.loader import find_incident_time, load_csv
from glitch_hunter.schema import EvidenceLevel
from glitch_hunter.signals import fit_baseline
from glitch_hunter.simulator import generate_normal
from glitch_hunter.train import MODEL_PATH

LOOKBACK_SECONDS = 120


def rank_candidates(events, incident_time):
    start = incident_time - pd.Timedelta(seconds=LOOKBACK_SECONDS)
    first_per_signal = {}
    for event in events:  # already in time order
        if start <= event.time < incident_time:
            first_per_signal.setdefault(event.signal, event)

    recent = list(first_per_signal.values())
    if not recent:
        return []
    longest_lead = (incident_time - recent[0].time).total_seconds()

    candidates = []
    for event in recent:
        lead = (incident_time - event.time).total_seconds()
        followers = [e.signal for e in recent if e.time > event.time]
        support = len(followers) / max(len(recent) - 1, 1)
        magnitude = min(event.peak_z / 10, 1)
        score = 50 * lead / longest_lead + 30 * support + 20 * magnitude
        candidates.append(
            {"event": event, "score": round(score), "lead": lead, "followers": followers}
        )
    return sorted(candidates, key=lambda c: c["score"], reverse=True)


def evidence_level(candidates):
    if not candidates:
        return EvidenceLevel.INSUFFICIENT
    if len(candidates[0]["followers"]) >= 2:
        return EvidenceLevel.STRONG
    return EvidenceLevel.MODERATE


def explain(candidates):
    if not candidates:
        return "Insufficient evidence: no likely precursor was found."
    top = candidates[0]
    event = top["event"]
    text = (
        f"The earliest strong candidate precursor is that {event.signal} "
        f"{event.direction}, {top['lead']:.0f} s before the incident."
    )
    if top["followers"]:
        text += f" It was followed by changes in {', '.join(top['followers'])}."
    return text + " This is a correlation in time, not proof of cause."


def main():
    df = load_csv(sys.argv[1])
    incident = find_incident_time(df)
    if incident is None:
        print("No incident in this file.")
        return

    events = build_timeline(fit_baseline(generate_normal(seed=42)), df)
    candidates = rank_candidates(events, incident)

    for rank, c in enumerate(candidates, 1):
        print(f"{rank}. {c['event'].signal}: evidence score {c['score']}")
    print(f"Evidence level: {evidence_level(candidates)}")
    print(explain(candidates))

    before = df[df["timestamp"] < incident]
    alarm = detector.detect(detector.load(MODEL_PATH), before)
    if alarm.any():
        first = before.loc[alarm, "timestamp"].iloc[0]
        print(f"Isolation Forest first alarm: {first:%H:%M:%S}")
    else:
        print("Isolation Forest raised no alarm before the incident.")


if __name__ == "__main__":
    main()