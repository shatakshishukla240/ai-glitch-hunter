const clock = (time) => time.slice(11); // keep only HH:MM:SS

export default function Results({ result }) {
  const { incident_time, events, candidates } = result;
  const first = events[0];
  const lead =
    first && incident_time
      ? (new Date(incident_time) - new Date(first.time)) / 1000
      : null;

  return (
    <>
      <section>
        <h2>Status: {incident_time ? "INCIDENT" : "No incident"}</h2>
        <p>Incident time: {incident_time ? clock(incident_time) : "none"}</p>
        <p>Earliest deviation: {first ? clock(first.time) : "none"}</p>
        <p>Lead time: {lead !== null ? `${lead} seconds` : "not available"}</p>
        <p>Evidence level: {result.evidence_level ?? "not applicable"}</p>
      </section>

      <section>
        <h2>Incident timeline</h2>
        <ul>
          {events.map((e) => (
            <li key={`${e.signal}-${e.time}`}>
              <strong>{clock(e.time)}</strong> {e.signal} {e.direction}
            </li>
          ))}
          {incident_time && (
            <li>
              <strong>{clock(incident_time)}</strong> FAILURE
            </li>
          )}
        </ul>
      </section>

      <section>
        <h2>Candidate precursors</h2>
        <ol>
          {candidates.map((c) => (
            <li key={c.signal}>
              {c.signal}: evidence score {c.score}/100
            </li>
          ))}
        </ol>
      </section>

      <section>
        <h2>Explanation</h2>
        <p>{result.explanation}</p>
      </section>
    </>
  );
}