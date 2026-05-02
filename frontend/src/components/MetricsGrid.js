import React from "react";

/**
 * MetricsGrid — displays 5 metric cards.
 * Each card shows: name, value, a visual bar, and a benchmark label.
 *
 * Interview note:
 *   The bar width is computed as a normalised percentage against a max value
 *   so we get a quick visual of how the metric compares to a ceiling.
 *   Colour coding: green = good, amber = watch, red = needs attention.
 */

const METRIC_CONFIG = [
  {
    key: "lead_time_days",
    label: "Lead Time for Changes",
    unit: "days",
    icon: "⏱",
    description: "PR opened → deployed to prod",
    // Lower is better. Thresholds in days.
    thresholds: { good: 3, medium: 4 },
    maxBar: 7, // bar is full at 7 days
    lowerIsBetter: true,
  },
  {
    key: "cycle_time_days",
    label: "Cycle Time",
    unit: "days",
    icon: "🔄",
    description: "In Progress → Done",
    thresholds: { good: 3.5, medium: 5 },
    maxBar: 9,
    lowerIsBetter: true,
  },
  {
    key: "bug_rate_pct",
    label: "Bug Rate",
    unit: "%",
    icon: "🐛",
    description: "Bugs per completed issue",
    thresholds: { good: 10, medium: 25 },
    maxBar: 50,
    lowerIsBetter: true,
  },
  {
    key: "deployment_freq",
    label: "Deployment Frequency",
    unit: "/mo",
    icon: "🚀",
    description: "Prod deploys per month",
    thresholds: { good: 2.5, medium: 1.5 },
    maxBar: 5,
    lowerIsBetter: false,
  },
  {
    key: "pr_throughput",
    label: "PR Throughput",
    unit: "/mo",
    icon: "📦",
    description: "Merged PRs per month",
    thresholds: { good: 2.5, medium: 1.5 },
    maxBar: 5,
    lowerIsBetter: false,
  },
];

function getStatus(value, config) {
  const { thresholds, lowerIsBetter } = config;
  if (lowerIsBetter) {
    if (value <= thresholds.good)   return "good";
    if (value <= thresholds.medium) return "medium";
    return "bad";
  } else {
    if (value >= thresholds.good)   return "good";
    if (value >= thresholds.medium) return "medium";
    return "bad";
  }
}

function MetricCard({ config, value }) {
  const status = getStatus(value, config);
  const barPct  = Math.min(100, Math.round((value / config.maxBar) * 100));

  return (
    <div className={`metric-card metric-card--${status}`}>
      <div className="metric-card-top">
        <span className="metric-icon">{config.icon}</span>
        <span className={`metric-badge metric-badge--${status}`}>
          {status === "good" ? "Healthy" : status === "medium" ? "Watch" : "Action Needed"}
        </span>
      </div>
      <div className="metric-value">
        {value}
        <span className="metric-unit">{config.unit}</span>
      </div>
      <div className="metric-label">{config.label}</div>
      <div className="metric-desc">{config.description}</div>
      <div className="metric-bar-track">
        <div
          className={`metric-bar-fill metric-bar-fill--${status}`}
          style={{ width: `${barPct}%` }}
        />
      </div>
    </div>
  );
}

export default function MetricsGrid({ metrics }) {
  return (
    <div className="metrics-grid">
      {METRIC_CONFIG.map(cfg => (
        <MetricCard key={cfg.key} config={cfg} value={metrics[cfg.key]} />
      ))}
    </div>
  );
}
