"""Isolation Forest detector for unusual machine states."""

import joblib
import pandas as pd
from sklearn.ensemble import IsolationForest

from glitch_hunter.schema import MIN_PERSISTENCE_SAMPLES, SIGNAL_COLUMNS

FEATURES = list(SIGNAL_COLUMNS)


def anomaly_scores(model, df):
    """Higher score means more unusual."""
    return pd.Series(-model.score_samples(df[FEATURES]), index=df.index)


def train(train_df, validation_df, quantile=0.995):
    model = IsolationForest(n_estimators=200, random_state=42)
    model.fit(train_df[FEATURES])
    threshold = anomaly_scores(model, validation_df).quantile(quantile)
    return {"model": model, "threshold": float(threshold)}


def persistent(flags):
    """True once a flag has held for the required number of samples."""
    window = MIN_PERSISTENCE_SAMPLES
    return flags.astype(int).rolling(window).sum() == window


def detect(bundle, df):
    scores = anomaly_scores(bundle["model"], df)
    return persistent(scores > bundle["threshold"])


def save(bundle, path):
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(bundle, path)


def load(path):
    # Only load model files you created: joblib files can run code.
    return joblib.load(path)