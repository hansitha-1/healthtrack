// The one place that knows where the backend lives and how to call it.
const API_BASE_URL = import.meta.env.VITE_API_URL ?? "http://127.0.0.1:8000";
const REQUEST_TIMEOUT_MS = 8000;

// Errors whose message is safe and friendly to show directly to the user.
export class ApiError extends Error {}

async function request(path, options = {}) {
  let response;
  try {
    response = await fetch(`${API_BASE_URL}${path}`, {
      ...options,
      signal: AbortSignal.timeout(REQUEST_TIMEOUT_MS),
    });
  } catch (err) {
    // fetch only throws when no response arrived at all.
    if (err.name === "TimeoutError") {
      throw new ApiError("The server took too long to respond. Please try again.");
    }
    throw new ApiError(
      "Could not reach the server. Check your connection and try again."
    );
  }

  if (!response.ok) {
    throw new ApiError(await describeFailure(response));
  }
  return response.json();
}

async function describeFailure(response) {
  if (response.status === 422) {
    // FastAPI sends validation problems as: { detail: [{ loc: [...], msg: "..." }] }
    try {
      const body = await response.json();
      const first = body.detail?.[0];
      if (first?.msg) {
        const field = first.loc?.[first.loc.length - 1];
        return field ? `Invalid ${field}: ${first.msg}` : first.msg;
      }
    } catch {
      // Body wasn't JSON; fall through to the generic message.
    }
    return "The server rejected that entry. Please check your input.";
  }
  if (response.status >= 500) {
    return "Something went wrong on the server. Please try again in a moment.";
  }
  return `Request failed (status ${response.status}).`;
}

export function createSymptom({ patientId, description, severity }) {
  return request("/symptoms", {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({
      patient_id: patientId,
      description,
      severity,
    }),
  });
}

export function listSymptoms(patientId) {
  return request(`/symptoms/${patientId}`);
}


export function getSeverityTrend(patientId, days = 30) {
  return request(`/symptoms/${patientId}/trend?days=${days}`);
}