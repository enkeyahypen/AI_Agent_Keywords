import { useCallback, useEffect, useState } from "react";
import axios from "axios";

const API = axios.create({ baseURL: "" });

export default function App() {
  const [status, setStatus] = useState(null);
  const [backlog, setBacklog] = useState([]);
  const [changes, setChanges] = useState([]);
  const [loading, setLoading] = useState(false);
  const [message, setMessage] = useState("");

  const fetchAll = useCallback(async () => {
    try {
      const [statusRes, backlogRes, changesRes] = await Promise.all([
        API.get("/agent/status"),
        API.get("/keywords/backlog?limit=20"),
        API.get("/changes?limit=10"),
      ]);
      setStatus(statusRes.data);
      setBacklog(backlogRes.data.items || []);
      setChanges(changesRes.data.changes || []);
    } catch (e) {
      setMessage("Cannot reach API. Start backend on port 8000.");
    }
  }, []);

  useEffect(() => {
    fetchAll();
    const interval = setInterval(fetchAll, 30000);
    return () => clearInterval(interval);
  }, [fetchAll]);

  const runJob = async (job) => {
    setLoading(true);
    setMessage("");
    try {
      await API.post(`/agent/run/${job}`);
      setMessage(`Job '${job}' started`);
      setTimeout(fetchAll, 3000);
    } catch (e) {
      setMessage(e.response?.data?.detail || "Job failed");
    }
    setLoading(false);
  };

  const togglePause = async () => {
    if (status?.paused) {
      await API.post("/agent/resume");
    } else {
      await API.post("/agent/pause");
    }
    fetchAll();
  };

  const setMode = async (mode) => {
    await API.post(`/agent/autonomy/${mode}`);
    fetchAll();
  };

  return (
    <div className="app">
      <header>
        <h1>Autonomous SEO Agent</h1>
        <span className={`badge ${status?.paused ? "paused" : "active"}`}>
          {status?.paused ? "PAUSED" : "ACTIVE"} · {status?.autonomy_mode || "suggest"}
        </span>
      </header>

      {message && <p style={{ marginBottom: "1rem", color: "#6b7280" }}>{message}</p>}

      <div className="grid">
        <div className="card">
          <h2>Queue Depth</h2>
          <div className="value">{status?.queue_depth ?? "—"}</div>
        </div>
        <div className="card">
          <h2>Pending PRs</h2>
          <div className="value">{status?.pending_prs ?? "—"}</div>
        </div>
        <div className="card">
          <h2>Last Ingestion</h2>
          <div className="value" style={{ fontSize: "0.9rem" }}>
            {status?.last_ingestion ? new Date(status.last_ingestion).toLocaleString() : "—"}
          </div>
        </div>
        <div className="card">
          <h2>Last Analysis</h2>
          <div className="value" style={{ fontSize: "0.9rem" }}>
            {status?.last_analysis ? new Date(status.last_analysis).toLocaleString() : "—"}
          </div>
        </div>
      </div>

      <div className="actions">
        <button className="primary" disabled={loading} onClick={() => runJob("full")}>
          Run Full Pipeline
        </button>
        <button className="secondary" disabled={loading} onClick={() => runJob("ingestion")}>
          Ingestion
        </button>
        <button className="secondary" disabled={loading} onClick={() => runJob("analysis")}>
          Analysis
        </button>
        <button className="secondary" disabled={loading} onClick={() => runJob("publish")}>
          Publish
        </button>
        <button className={status?.paused ? "primary" : "danger"} onClick={togglePause}>
          {status?.paused ? "Resume Agent" : "Pause Agent"}
        </button>
        <button className="secondary" onClick={() => setMode("observe")}>Observe</button>
        <button className="secondary" onClick={() => setMode("suggest")}>Suggest</button>
        <button className="secondary" onClick={() => setMode("auto_staging")}>Auto Staging</button>
        <button className="secondary" onClick={() => setMode("auto_prod")}>Auto Prod</button>
      </div>

      <h2 className="section-title">Keyword Backlog</h2>
      <table>
        <thead>
          <tr>
            <th>Keyword</th>
            <th>Score</th>
            <th>Intent</th>
            <th>Action</th>
          </tr>
        </thead>
        <tbody>
          {backlog.map((item) => (
            <tr key={item.keyword}>
              <td>{item.keyword}</td>
              <td>{item.composite_score}</td>
              <td>{item.intent}</td>
              <td><span className="action-tag">{item.recommended_action}</span></td>
            </tr>
          ))}
          {backlog.length === 0 && (
            <tr><td colSpan={4}>No keywords yet. Run ingestion + analysis.</td></tr>
          )}
        </tbody>
      </table>

      <h2 className="section-title" style={{ marginTop: "2rem" }}>Audit Trail</h2>
      <table>
        <thead>
          <tr>
            <th>Change ID</th>
            <th>Action</th>
            <th>Status</th>
            <th>PR</th>
          </tr>
        </thead>
        <tbody>
          {changes.map((c) => (
            <tr key={c.change_id}>
              <td>{c.change_id}</td>
              <td>{c.action}</td>
              <td>{c.status}</td>
              <td>{c.pr_url ? <a href={c.pr_url} target="_blank" rel="noreferrer">View PR</a> : "—"}</td>
            </tr>
          ))}
          {changes.length === 0 && (
            <tr><td colSpan={4}>No changes logged yet.</td></tr>
          )}
        </tbody>
      </table>
    </div>
  );
}
