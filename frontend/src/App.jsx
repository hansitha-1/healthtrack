import { useState } from "react";
import SymptomForm from "./components/SymptomForm";

function App() {
  const [patientId, setPatientId] = useState(1);

  return (
    <main className="app">
      <h1>HealthTrack</h1>
      <p className="subtitle">Log your symptoms and track them over time.</p>

      <div className="card patient-picker">
        <label htmlFor="patientId">Patient ID</label>
        <input
          id="patientId"
          type="number"
          min="1"
          value={patientId}
          onChange={(e) => setPatientId(Number(e.target.value))}
        />
      </div>

      <SymptomForm patientId={patientId} />
    </main>
  );
}

export default App;