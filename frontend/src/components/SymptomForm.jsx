import { useState } from "react";
import { createSymptom } from "../api";

function SymptomForm({ patientId, onCreated }) {
  const [description, setDescription] = useState("");
  const [severity, setSeverity] = useState(5);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");

  async function handleSubmit(event) {
    event.preventDefault(); // stop the browser from reloading the page
    setError("");
    setSuccess("");

    // Check the easy mistakes here, before bothering the server.
    if (!Number.isInteger(patientId) || patientId < 1) {
      setError("Please enter a valid patient ID (1 or higher).");
      return;
    }
    if (description.trim() === "") {
      setError("Please describe your symptom.");
      return;
    }

    setSubmitting(true);
    try {
      await createSymptom({
        patientId,
        description: description.trim(),
        severity,
      });
      setDescription("");
      setSeverity(5);
      setSuccess("Symptom logged successfully.");
      if (onCreated) onCreated();
    } catch (err) {
      setError(err.message);
    } finally {
      setSubmitting(false);
    }
  }

  return (
    <form className="card" onSubmit={handleSubmit}>
      <h2>Log a symptom</h2>

      <label htmlFor="description">What are you experiencing?</label>
      <input
        id="description"
        type="text"
        maxLength={500}
        value={description}
        onChange={(e) => setDescription(e.target.value)}
        placeholder="e.g. Headache behind the eyes"
      />

      <label htmlFor="severity">
        Severity: <strong>{severity}</strong> / 10
      </label>
      <input
        id="severity"
        type="range"
        min="1"
        max="10"
        value={severity}
        onChange={(e) => setSeverity(Number(e.target.value))}
      />

      <button type="submit" disabled={submitting}>
        {submitting ? "Saving..." : "Log symptom"}
      </button>

      {error && <p className="message error" role="alert">{error}</p>}
      {success && <p className="message success" role="status">{success}</p>}
    </form>
  );
}

export default SymptomForm;