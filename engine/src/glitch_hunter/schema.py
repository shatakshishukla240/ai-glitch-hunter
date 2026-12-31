"""Shared data format and core types."""

from dataclasses import dataclass
from enum import StrEnum

import pandas as pd

TIMESTAMP_COLUMN = "timestamp"
INCIDENT_COLUMN = "incident"
SIGNAL_COLUMNS = ("temperature", "pressure", "vibration", "speed", "current")
REQUIRED_COLUMNS = (TIMESTAMP_COLUMN, *SIGNAL_COLUMNS, INCIDENT_COLUMN)

SAMPLE_INTERVAL_SECONDS = 1
MIN_PERSISTENCE_SAMPLES = 5


class EvidenceLevel(StrEnum):
    STRONG = "strong"
    MODERATE = "moderate"
    INSUFFICIENT = "insufficient"


@dataclass(frozen=True)
class Deviation:
    """A sustained departure of one signal from normal behaviour."""

    signal: str
    onset: pd.Timestamp
    confirmed_at: pd.Timestamp

    def __post_init__(self):
        if self.confirmed_at < self.onset:
            raise ValueError("confirmed_at cannot be before onset")

    def lead_time_seconds(self, incident_time: pd.Timestamp) -> float:
        return (incident_time - self.onset).total_seconds()