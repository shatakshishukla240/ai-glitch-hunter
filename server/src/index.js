import express from "express";
import mongoose from "mongoose";
import multer from "multer";
import Analysis from "./analysis.js";
import dns from "node:dns";

dns.setServers(["8.8.8.8", "1.1.1.1"]); // public DNS from Google and Cloudflare

const app = express();
// multer keeps the uploaded file in memory, up to 5 MB
const upload = multer({ limits: { fileSize: 5 * 1024 * 1024 } });

// Route 1: upload, analyse, save
app.post("/api/analyses", upload.single("file"), async (req, res) => {
  if (!req.file) return res.status(400).json({ error: "No file uploaded" });

  // Pack the file again to send it to Python
  const form = new FormData();
  form.append("file", new Blob([req.file.buffer]), req.file.originalname);

  let response;
  try {
    // "await" means: wait for the reply before continuing
    response = await fetch(`${process.env.ENGINE_URL}/analyze`, {
      method: "POST",
      body: form,
    });
  } catch {
    return res.status(502).json({ error: "Engine is not running" });
  }

  const result = await response.json();
  if (!response.ok) {
    return res.status(response.status).json({ error: result.detail });
  }

  // Keep only the 300 readings leading up to the incident
  const found = result.readings.findIndex((r) => r.incident === 1);
  const end = found === -1 ? result.readings.length : found + 1;
  result.readings = result.readings.slice(Math.max(0, end - 300), end);

  const saved = await Analysis.create({
    ...result, // copy every field from the engine's result
    filename: req.file.originalname,
  });
  res.status(201).json(saved);
});

// Route 2: list the latest 50, without the large fields
app.get("/api/analyses", async (req, res) => {
  const list = await Analysis.find()
    .select("filename incident_time evidence_level createdAt")
    .sort({ createdAt: -1 })
    .limit(50);
  res.json(list);
});

// Route 3: one analysis by its id
app.get("/api/analyses/:id", async (req, res) => {
  if (!mongoose.isValidObjectId(req.params.id)) {
    return res.status(400).json({ error: "Invalid id" });
  }
  const found = await Analysis.findById(req.params.id);
  if (!found) return res.status(404).json({ error: "Not found" });
  res.json(found);
});

// Catches errors from any route above
app.use((error, req, res, next) => {
  console.error(error);
  const status = error.code === "LIMIT_FILE_SIZE" ? 413 : 500;
  res.status(status).json({ error: error.message });
});

// Connect to the database first, then start listening
await mongoose.connect(process.env.MONGODB_URI);
app.listen(process.env.PORT, () =>
  console.log(`Server on http://localhost:${process.env.PORT}`)
);