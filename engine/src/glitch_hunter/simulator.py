"""Generate simulated factory sensor data."""

from pathlib import Path

import numpy as np
import pandas as pd

from glitch_hunter.schema import (
    INCIDENT_COLUMN,
    REQUIRED_COLUMNS,
    SIGNAL_COLUMNS,
    TIMESTAMP_COLUMN,
)

OUTPUT_PATH = Path(__file__).parents[2] / "data" / "raw" / "normal.csv"


def _drift(rng, n, std, memory):
    """Noise where each value depends on the previous one."""
    values = np.empty(n)
    values[0] = rng.normal(0, std)
    step_std = std * np.sqrt(1 - memory**2)
    for i in range(1, n):
        values[i] = memory * values[i - 1] + rng.normal(0, step_std)
    return values


def generate_normal(duration_seconds=14400, seed=42, start="2026-01-15 08:00:00"):
    rng = np.random.default_rng(seed)
    n = duration_seconds

    load = _drift(rng, n, std=1.0, memory=0.99)
    slow_load = pd.Series(load).ewm(alpha=1 / 30, adjust=False).mean().to_numpy()
    speed = 1.5 + _drift(rng, n, std=0.01, memory=0.8)

    df = pd.DataFrame(
        {
            TIMESTAMP_COLUMN: pd.date_range(start, periods=n, freq="s"),
            "temperature": 40 + 1.2 * slow_load + rng.normal(0, 0.15, n),
            "pressure": 80 + _drift(rng, n, std=0.3, memory=0.95),
            "vibration": 2.1
            + 1.5 * (speed - 1.5)
            + 0.05 * load
            + rng.normal(0, 0.05, n),
            "speed": speed,
            "current": 4.2
            + 0.25 * load
            + 2.0 * (speed - 1.5)
            + rng.normal(0, 0.05, n),
            INCIDENT_COLUMN: 0,
        }
    )
    return df[list(REQUIRED_COLUMNS)].round({column: 3 for column in SIGNAL_COLUMNS})


def main():
    df = generate_normal()
    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(OUTPUT_PATH, index=False)
    print(f"Wrote {len(df)} rows to {OUTPUT_PATH}")


if __name__ == "__main__":
    main()