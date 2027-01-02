"""HTTP API for the investigation engine."""

from fastapi import FastAPI, File, HTTPException, UploadFile

from glitch_hunter import detector
from glitch_hunter.events import build_timeline
from glitch_hunter.investigate import evidence_level, explain, rank_candidates
from glitch_hunter.loader import find_incident_time, load_csv
from glitch_hunter.signals import fit_baseline
from glitch_hunter.simulator import generate_normal
from glitch_hunter.train import MODEL_PATH

MAX_BYTES = 5 * 1024 * 1024

app = FastAPI(title="AI Glitch Hunter Engine")
baseline = fit_baseline(generate_normal(seed=42))
model = detector.load(MODEL_PATH) if MODEL_PATH.exists() else None


def event_to_dict(event):
    return {
        "time": str(event.time),
        "signal": event.signal,
        "direction": event.direction,
        "peak_z": round(event.peak_z, 1),
    }


@app.get("/health")
def health():
    return {"status": "ok", "model_loaded": model is not None}


@app.post("/analyze")
def analyze(file: UploadFile = File(...)):
    if file.size > MAX_BYTES:
        raise HTTPException(413, "File is larger than 5 MB")
    try:
        df = load_csv(file.file)
    except ValueError as error:
        raise HTTPException(400, str(error))

    incident = find_incident_time(df)
    events = build_timeline(baseline, df)
    candidates = [] if incident is None else rank_candidates(events, incident)

    first_alarm = None
    before = df if incident is None else df[df["timestamp"] < incident]
    if model is not None and not before.empty:
        alarm = detector.detect(model, before)
        if alarm.any():
            first_alarm = str(before.loc[alarm, "timestamp"].iloc[0])

    return {
        "incident_time": None if incident is None else str(incident),
        "events": [event_to_dict(e) for e in events],
        "candidates": [
            {
                **event_to_dict(c["event"]),
                "score": c["score"],
                "lead_seconds": c["lead"],
            }
            for c in candidates
        ],
        "evidence_level": None if incident is None else evidence_level(candidates),
        "explanation": "No incident in this file."
        if incident is None
        else explain(candidates),
        "model_first_alarm": first_alarm,
        "readings": df.astype({"timestamp": str}).to_dict(orient="records"),
    }