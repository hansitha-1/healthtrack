import { useEffect, useState } from "react";
import { listSymptoms } from "../api";
import { formatTimestamp } from "../dates";

function severityLevel(severity) {
  if (severity >= 8) return "high";
  if (severity >= 4) return "medium";
  return "low";
}

function SymptomTable({ patientId, refreshKey }) {
  const [logs, setLogs] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [retryCount, setRetryCount] = useState(0);

  const validPatient = Number.isInteger(patientId) && patientId >= 1;

  useEffect(() => {
    if (!validPatient) return;

    // If the patient changes while a request is in flight, the old answer
    // must not overwrite the new one. This flag lets us ignore stale answers.
    let ignore = false;

    setLoading(true);
    setError("");
    listSymptoms(patientId)
      .then((data) => {
        if (!ignore) setLogs(data);
      })
      .catch((err) => {
        if (!ignore) setError(err.message);
      })
      .finally(() => {
        if (!ignore) setLoading(false);
      });

    return () => {
      ignore = true;
    };
    }, [patientId, refreshKey, retryCount, validPatient]);

  let content;
  if (!validPatient) {
    content = <p className="muted">Enter a valid patient ID to see logs.</p>;
    } else if (error) {
    content = (
      <div>
        <p className="message error" role="alert">{error}</p>
        <button
          type="button"
          className="retry"
          onClick={() => setRetryCount((count) => count + 1)}
        >
          Try again
        </button>
      </div>
    );
  } else if (loading && logs.length === 0) {
    content = <p className="muted">Loading...</p>;
  } else if (logs.length === 0) {
    content = <p className="muted">No symptoms logged yet for patient {patientId}.</p>;
  } else {
    content = (
      <div className="table-wrapper">
        <table>
          <thead>
            <tr>
              <th>#</th>
              <th>Date &amp; time</th>
              <th>Symptom</th>
              <th>Severity</th>
            </tr>
          </thead>
          <tbody>
            {logs.map((log, index) => (
              <tr key={log.id}>
                <td>{index + 1}</td>
                <td>{formatTimestamp(log.timestamp)}</td>
                <td>{log.description}</td>
                                <td>
                  <span className={`badge badge-${severityLevel(log.severity)}`}>
                    {log.severity} / 10
                  </span>
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    );
  }

  return (
    <section className="card">
      <h2>Symptom history</h2>
      {content}
    </section>
  );
}

export default SymptomTable;