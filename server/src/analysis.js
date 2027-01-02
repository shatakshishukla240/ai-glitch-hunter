import mongoose from "mongoose";

const schema = new mongoose.Schema(
  {
    filename: String,
    incident_time: String,
    evidence_level: String,
    explanation: String,
    model_first_alarm: String,
    events: [Object],      // a list of objects
    candidates: [Object],
    readings: [Object],
  },
  { timestamps: true }     // adds createdAt and updatedAt
);

export default mongoose.model("Analysis", schema);