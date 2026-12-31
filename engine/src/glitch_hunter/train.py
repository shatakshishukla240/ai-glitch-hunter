"""Train the detector, save it and report how it performs."""

from pathlib import Path

import pandas as pd

from glitch_hunter import detector
from glitch_hunter.faults import FAULT_CHAINS, generate_fault
from glitch_hunter.simulator import generate_normal

MODEL_PATH = Path(__file__).parents[2] / "models" / "isolation_forest.joblib"


def main():
    bundle = detector.train(
        generate_normal(seed=42), generate_normal(seed=100)
    )
    detector.save(bundle, MODEL_PATH)

    alarm = detector.detect(bundle, generate_normal(seed=200))
    episodes = (alarm & ~alarm.shift(fill_value=False)).sum()
    print(f"False alarms per hour: {episodes / (len(alarm) / 3600):.2f}")

    for fault in FAULT_CHAINS:
        df, truth = generate_fault(fault)
        alarm = detector.detect(bundle, df)
        start = pd.Timestamp(truth["first_onset"])
        hits = df.loc[alarm & (df["timestamp"] >= start), "timestamp"]
        if hits.empty:
            print(f"{fault}: not detected")
        else:
            delay = (hits.iloc[0] - start).total_seconds()
            print(f"{fault}: alarm {delay:.0f} s after the first change")


if __name__ == "__main__":
    main()