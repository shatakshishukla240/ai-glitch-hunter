"""Load and validate sensor CSV files."""

import numpy as np
import pandas as pd

from glitch_hunter.schema import (
    INCIDENT_COLUMN,
    REQUIRED_COLUMNS,
    SAMPLE_INTERVAL_SECONDS,
    SIGNAL_COLUMNS,
    TIMESTAMP_COLUMN,
)


class DataValidationError(ValueError):
    """Raised when input data does not match the expected format."""


def load_csv(path) -> pd.DataFrame:
    df = pd.read_csv(path)

    missing = [c for c in REQUIRED_COLUMNS if c not in df.columns]
    if missing:
        raise DataValidationError(f"Missing columns: {missing}")
    if df.empty:
        raise DataValidationError("The file has no data rows")

    df = df[list(REQUIRED_COLUMNS)].copy()

    df[TIMESTAMP_COLUMN] = pd.to_datetime(
        df[TIMESTAMP_COLUMN], format="%Y-%m-%d %H:%M:%S", errors="coerce"
    )
    if df[TIMESTAMP_COLUMN].isna().any():
        raise DataValidationError("Invalid or missing timestamp")

    for column in SIGNAL_COLUMNS:
        df[column] = pd.to_numeric(df[column], errors="coerce")
        if not np.isfinite(df[column]).all():
            raise DataValidationError(f"Invalid or missing value in '{column}'")

    if not df[INCIDENT_COLUMN].isin([0, 1]).all():
        raise DataValidationError("'incident' must contain only 0 or 1")

    gaps = df[TIMESTAMP_COLUMN].diff().dropna()
    if (gaps != pd.Timedelta(seconds=SAMPLE_INTERVAL_SECONDS)).any():
        raise DataValidationError(
            "Timestamps must be in order, exactly one second apart"
        )

    return df


def find_incident_time(df: pd.DataFrame) -> pd.Timestamp | None:
    """Return the time of the first incident, or None if there is none."""
    incidents = df.loc[df[INCIDENT_COLUMN] == 1, TIMESTAMP_COLUMN]
    return None if incidents.empty else incidents.iloc[0]