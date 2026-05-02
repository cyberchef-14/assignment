import React, { useState } from "react";

/**
 * InsightsPanel — renders one insight card per metric.
 * Each card is expandable to show action suggestions.
 *
 * Interview note:
 *   We receive the insights array from GET /insights/<id>.
 *   The backend already computed the status + text —
 *   this component is purely presentational.
 */

const STATUS_META = {
  good:   { icon: "✓", label: "Healthy",        color: "green" },
  medium: { icon: "⚠", label: "Watch",          color: "amber" },
  high:   { icon: "↑", label: "High",           color: "red"   },
  low:    { icon: "↓", label: "Low",            color: "red"   },
  bad:    { icon: "✕", label: "Needs Attention", color: "red"  },
};

function InsightCard({ insight }) {
  const [expanded, setExpanded] = useState(false);
  const meta = STATUS_META[insight.status] || STATUS_META["medium"];

  return (
    <div className={`insight-card insight-card--${meta.color}`}>
      <div className="insight-header" onClick={() => setExpanded(e => !e)}>
        <div className="insight-header-left">
          <span className={`insight-status-dot insight-status-dot--${meta.color}`}>
            {meta.icon}
          </span>
          <div>
            <div className="insight-metric-name">{insight.metric}</div>
            <div className="insight-value">{insight.value}</div>
          </div>
        </div>
        <div className="insight-header-right">
          <span className={`insight-badge insight-badge--${meta.color}`}>{meta.label}</span>
          <span className="insight-toggle">{expanded ? "▲" : "▼"}</span>
        </div>
      </div>

      {expanded && (
        <div className="insight-body">
          <p className="insight-explanation">{insight.explanation}</p>
          <div className="insight-suggestions">
            <div className="suggestions-title">Suggested Actions</div>
            <ul>
              {insight.suggestions.map((s, i) => (
                <li key={i}>{s}</li>
              ))}
            </ul>
          </div>
        </div>
      )}
    </div>
  );
}

export default function InsightsPanel({ insights }) {
  if (!insights) return null;
  return (
    <div className="insights-panel">
      {insights.map((ins, i) => (
        <InsightCard key={i} insight={ins} />
      ))}
    </div>
  );
}
