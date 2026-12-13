// The one place that knows where the backend lives and how to call it.
const API_BASE_URL = import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8000";

export async function createSymptom({ patientId, description, severity }) {
  const response = await fetch(`${API_BASE_URL}/symptoms`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      patient_id: patientId,
      description,
      severity,
    }),
  });

  if (!response.ok) {
    throw new Error(`The server rejected the entry (status ${response.status}).`);
  }

  return response.json();
}

export async function listSymptoms(patientId) {
  const response = await fetch(`${API_BASE_URL}/symptoms/${patientId}`);

  if (!response.ok) {
    throw new Error(`Could not load symptoms (status ${response.status}).`);
  }

  return response.json();
}