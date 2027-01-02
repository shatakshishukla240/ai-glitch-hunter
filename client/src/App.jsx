import { useState } from "react";
import Results from "./Results.jsx";

export default function App() {
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [loading, setLoading] = useState(false);

  async function handleFile(event) {
    const file = event.target.files[0];
    if (!file) return;

    setError("");
    setResult(null);
    setLoading(true);

    const form = new FormData();
    form.append("file", file);

    try {
      const response = await fetch("/api/analyses", {
        method: "POST",
        body: form,
      });
      const data = await response.json().catch(() => ({}));
      if (!response.ok) throw new Error(data.error || "Is the server running?");
      setResult(data);
    } catch (err) {
      setError(err.message);
    } finally {
      setLoading(false);
      event.target.value = ""; // allows choosing the same file again
    }
  }

  return (
    <main>
      <h1>AI Glitch Hunter</h1>
      <p>Don’t hunt the anomaly. Hunt the sequence.</p>
      <input type="file" accept=".csv" onChange={handleFile} disabled={loading} />
      {loading && <p>Investigating…</p>}
      {error && <p className="error">{error}</p>}
      {result && <Results result={result} />}
    </main>
  );
}