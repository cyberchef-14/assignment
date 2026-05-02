import React, { useState, useEffect } from "react";
import DeveloperSelector from "./components/DeveloperSelector";
import MetricsGrid from "./components/MetricsGrid";
import InsightsPanel from "./components/InsightsPanel";
import "./App.css";

const API = "http://localhost:5000";

export default function App() {
  const [developers, setDevelopers] = useState([]);
  const [selectedDev, setSelectedDev] = useState(null);
  const [metrics, setMetrics]         = useState(null);
  const [insights, setInsights]       = useState(null);
  const [loading, setLoading]         = useState(false);

  // Fetch developer list on mount
  useEffect(() => {
    fetch(`${API}/developers`)
      .then(r => r.json())
      .then(data => {
        setDevelopers(data);
        setSelectedDev(data[0]); // auto-select first developer
      })
      .catch(() => console.error("Could not reach backend. Is Flask running on :5000?"));
  }, []);

  // Fetch metrics + insights whenever selected developer changes
  useEffect(() => {
    if (!selectedDev) return;
    setLoading(true);
    setMetrics(null);
    setInsights(null);

    const id = selectedDev.developer_id;
    Promise.all([
      fetch(`${API}/metrics/${id}`).then(r => r.json()),
      fetch(`${API}/insights/${id}`).then(r => r.json()),
    ]).then(([m, i]) => {
      setMetrics(m.metrics);
      setInsights(i.insights);
      setLoading(false);
    });
  }, [selectedDev]);

  return (
    <div className="app">
      {/* ── Header ── */}
      <header className="app-header">
        <div className="header-inner">
          <div className="header-title">
            <span className="header-icon">◈</span>
            <div>
              <h1>Dev Pulse</h1>
              <p className="header-sub">Individual Contributor Productivity Dashboard</p>
            </div>
          </div>
          <DeveloperSelector
            developers={developers}
            selected={selectedDev}
            onChange={setSelectedDev}
          />
        </div>
      </header>

      {/* ── Main Content ── */}
      <main className="app-main">
        {loading && (
          <div className="loading-state">
            <div className="spinner" />
            <p>Computing metrics…</p>
          </div>
        )}

        {!loading && metrics && selectedDev && (
          <>
            <section className="section">
              <h2 className="section-title">
                <span className="section-dot green" /> Metrics Overview
              </h2>
              <MetricsGrid metrics={metrics} />
            </section>

            <section className="section">
              <h2 className="section-title">
                <span className="section-dot amber" /> Insights &amp; Actions
              </h2>
              <InsightsPanel insights={insights} />
            </section>
          </>
        )}

        {!loading && !metrics && (
          <div className="empty-state">
            <p>Select a developer to view their metrics.</p>
          </div>
        )}
      </main>
    </div>
  );
}
