import { useEffect, useState } from "react";
import {
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from "recharts";
import { getSeverityTrend } from "../api";
import { formatDay } from "../dates";

function SeverityChart({ patientId, refreshKey }) {
  const [points, setPoints] = useState([]);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");
  const [retryCount, setRetryCount] = useState(0);

  const validPatient = Number.isInteger(patientId) && patientId >= 1;

  useEffect(() => {
    if (!validPatient) return;

    let ignore = false; // ignore stale answers if the patient changes mid-request

    setLoading(true);
    setError("");
    getSeverityTrend(patientId)
      .then((data) => {
        if (!ignore) setPoints(data);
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

  const chartData = points.map((point) => ({
    ...point,
    label: formatDay(point.day),
  }));

  let content;
  if (!validPatient) {
    content = <p className="muted">Enter a valid patient ID to see the trend.</p>;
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
  } else if (loading && points.length === 0) {
    content = <p className="muted">Loading...</p>;
  } else if (points.length === 0) {
    content = (
      <p className="muted">
        No symptoms logged in the last 30 days for patient {patientId}.
      </p>
    );
  } else {
    content = (
      <div className="chart-box">
        <ResponsiveContainer width="100%" height="100%">
          <LineChart
            data={chartData}
            margin={{ top: 10, right: 20, bottom: 5, left: 0 }}
          >
            <CartesianGrid strokeDasharray="3 3" stroke="#e5e7eb" />
            <XAxis dataKey="label" />
            <YAxis
              domain={[0, 10]}
              ticks={[0, 2, 4, 6, 8, 10]}
              allowDecimals={false}
            />
            <Tooltip
              formatter={(value) => [`${value} / 10`, "Average severity"]}
            />
            <Line
              type="monotone"
              dataKey="average_severity"
              stroke="#0f766e"
              strokeWidth={2}
              dot={{ r: 4 }}
              isAnimationActive={false}
            />
          </LineChart>
        </ResponsiveContainer>
      </div>
    );
  }

  return (
    <section className="card">
      <h2>Severity trend (last 30 days)</h2>
      <p className="muted">Average severity per day, from 0 to 10.</p>
      {content}
    </section>
  );
}

export default SeverityChart;