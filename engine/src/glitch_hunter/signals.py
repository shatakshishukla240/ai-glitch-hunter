"""Find when each signal first departs from normal."""

from glitch_hunter.detector import persistent
from glitch_hunter.schema import (
    MIN_PERSISTENCE_SAMPLES,
    SIGNAL_COLUMNS,
    TIMESTAMP_COLUMN,
    Deviation,
)

Z_THRESHOLD = 4.0


def fit_baseline(train_df):
    """Learn each signal's normal mean and standard deviation."""
    columns = list(SIGNAL_COLUMNS)
    return {"mean": train_df[columns].mean(), "std": train_df[columns].std()}


def find_deviations(baseline, df):
    """Return sustained deviations, earliest first."""
    times = df[TIMESTAMP_COLUMN].reset_index(drop=True)
    found = []

    for signal in SIGNAL_COLUMNS:
        z = (df[signal] - baseline["mean"][signal]) / baseline["std"][signal]
        confirmed = persistent(z.abs() > Z_THRESHOLD).reset_index(drop=True)
        starts = confirmed & ~confirmed.shift(fill_value=False)

        for i in starts[starts].index:
            onset = times[i - MIN_PERSISTENCE_SAMPLES + 1]
            found.append(Deviation(signal, onset, times[i]))

    return sorted(found, key=lambda d: d.onset)