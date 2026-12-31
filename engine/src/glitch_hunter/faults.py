"""Inject fault chains with a known first change into normal data."""

import json
from pathlib import Path

import numpy as np
import pandas as pd

from glitch_hunter.schema import INCIDENT_COLUMN, SIGNAL_COLUMNS, TIMESTAMP_COLUMN
from glitch_hunter.simulator import generate_normal

OUTPUT_DIR = Path(__file__).parents[2] / "data" / "raw"

# (signal, delay after fault start, total change, seconds to reach it)
FAULT_CHAINS = {
    "conveyor": [
        ("speed", 0, -0.2, 10),
        ("vibration", 7, 1.5, 10),
        ("temperature", 14, 8.0, 8),
        ("current", 17, 2.0, 5),
    ],
    "motor": [
        ("vibration", 0, 1.5, 10),
        ("current", 7, 2.0, 8),
        ("temperature", 12, 8.0, 8),
    ],
}
FAILURE_DELAY = 23
BLIP_BEFORE = 300


def generate_fault(fault="conveyor", seed=7, fault_start=1200, add_blip=True):
    """Return (data, truth) for one simulated failure."""
    if fault not in FAULT_CHAINS:
        raise ValueError(f"Unknown fault: {fault}")
    if fault_start < BLIP_BEFORE:
        raise ValueError(f"fault_start must be at least {BLIP_BEFORE}")

    failure = fault_start + FAILURE_DELAY
    df = generate_normal(failure + 1, seed=seed)
    times = df[TIMESTAMP_COLUMN]
    chain = []

    for signal, delay, change, ramp_seconds in FAULT_CHAINS[fault]:
        begin = fault_start + delay
        ramp = np.clip((np.arange(len(df)) - begin + 1) / ramp_seconds, 0, 1)
        df[signal] += change * ramp
        chain.append({"signal": signal, "onset": str(times[begin])})

    if add_blip:
        blip = fault_start - BLIP_BEFORE
        df.loc[blip : blip + 1, "pressure"] += 3.0  # .loc includes both ends

    df.loc[failure, "speed"] = 0.0
    df.loc[failure, INCIDENT_COLUMN] = 1
    df = df.round({column: 3 for column in SIGNAL_COLUMNS})

    truth = {
        "fault": fault,
        "first_signal": chain[0]["signal"],
        "first_onset": chain[0]["onset"],
        "incident_time": str(times[failure]),
        "chain": chain,
    }
    return df, truth


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    for fault in FAULT_CHAINS:
        df, truth = generate_fault(fault)
        df.to_csv(OUTPUT_DIR / f"fault_{fault}.csv", index=False)
        (OUTPUT_DIR / f"fault_{fault}_truth.json").write_text(
            json.dumps(truth, indent=2)
        )
        print(f"{fault}: first change {truth['first_signal']} at {truth['first_onset']}")


if __name__ == "__main__":
    main()