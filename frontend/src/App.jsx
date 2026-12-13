import { useState } from "react";
import SeverityChart from "./components/SeverityChart";
import SymptomForm from "./components/SymptomForm";
import SymptomTable from "./components/SymptomTable";

function App() {
  const [patientId, setPatientId] = useState(1);
  // Bumped each time a symptom is saved, which tells the table and chart to reload.
  const [refreshKey, setRefreshKey] = useState(0);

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

      <SymptomForm
        patientId={patientId}
        onCreated={() => setRefreshKey((key) => key + 1)}
      />
      <SeverityChart patientId={patientId} refreshKey={refreshKey} />
      <SymptomTable patientId={patientId} refreshKey={refreshKey} />
    </main>
  );
}

export default App;