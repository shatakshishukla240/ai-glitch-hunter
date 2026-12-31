"""Turn deviations into a readable event timeline."""

import sys
from dataclasses import dataclass

import pandas as pd

from glitch_hunter.loader import find_incident_time, load_csv
from glitch_hunter.signals import Z_THRESHOLD, find_deviations, fit_baseline
from glitch_hunter.simulator import generate_normal


@dataclass(frozen=True)
class Event:
    time: pd.Timestamp
    signal: str
    direction: str
    peak_z: float
    confirmed_at: pd.Timestamp


def build_timeline(baseline, df, incident_time=None):
    """Return events before the incident, earliest first."""
    if incident_time is None:
        incident_time = find_incident_time(df)
    if incident_time is not None:
        df = df[df["timestamp"] < incident_time]

    events = []
    for d in find_deviations(baseline, df):
        mean = baseline["mean"][d.signal]
        std = baseline["std"][d.signal]
        z = (df.loc[df["timestamp"] >= d.onset, d.signal] - mean) / std
        # Keep only this episode: stop when the signal returns to normal.
        episode = z[~(z.abs() <= Z_THRESHOLD).cummax()]
        events.append(
            Event(
                time=d.onset,
                signal=d.signal,
                direction="rose" if episode.iloc[0] > 0 else "fell",
                peak_z=float(episode.abs().max()),
                confirmed_at=d.confirmed_at,
            )
        )
    return events


def main():
    df = load_csv(sys.argv[1])
    baseline = fit_baseline(generate_normal(seed=42))
    incident = find_incident_time(df)

    for e in build_timeline(baseline, df):
        print(f"{e.time:%H:%M:%S}  {e.signal} {e.direction} (peak z = {e.peak_z:.1f})")
    if incident is not None:
        print(f"{incident:%H:%M:%S}  INCIDENT")


if __name__ == "__main__":
    main()