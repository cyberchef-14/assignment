"""
Developer Productivity Dashboard — Flask Backend
-------------------------------------------------
Reads data from Excel, computes 5 DORA-style metrics,
and returns insights + action suggestions via rule-based logic.

Interview explanation:
  - We load four sheets from Excel into pandas DataFrames.
  - Each metric is computed by grouping rows per developer and
    taking averages / counts of pre-calculated Excel columns.
  - The insight engine is just a set of if/elif thresholds —
    simple, transparent, and easy to tune.
"""

from flask import Flask, jsonify
from flask_cors import CORS
import pandas as pd

app = Flask(__name__)
CORS(app)  # Allow React dev-server (port 3000) to call this API

# ---------------------------------------------------------------------------
# 1. LOAD DATA
# ---------------------------------------------------------------------------
EXCEL_PATH = "data.xlsx"

def load_data():
    """Read all relevant sheets once at startup."""
    xl = pd.read_excel(EXCEL_PATH, sheet_name=None)
    return {
        "developers": xl["Dim_Developers"],
        "jira":        xl["Fact_Jira_Issues"],
        "prs":         xl["Fact_Pull_Requests"],
        "deployments": xl["Fact_CI_Deployments"],
        "bugs":        xl["Fact_Bug_Reports"],
    }

DATA = load_data()

# ---------------------------------------------------------------------------
# 2. METRIC COMPUTATION
# ---------------------------------------------------------------------------

def compute_metrics(developer_id: str) -> dict:
    """
    Returns a dict of 5 metrics for the given developer.

    Metric definitions (exact logic):
      - lead_time_days      : average of lead_time_days in Fact_CI_Deployments
                              (PR opened → deployed to prod)
      - cycle_time_days     : average of cycle_time_days in Fact_Jira_Issues
                              (In Progress → Done)
      - bug_rate_pct        : bugs_reported / completed_issues * 100
      - deployment_freq     : total deployments (prod) / number of distinct months
      - pr_throughput       : merged PRs / number of distinct months
    """
    dev_deploy = DATA["deployments"][DATA["deployments"]["developer_id"] == developer_id]
    dev_jira   = DATA["jira"][DATA["jira"]["developer_id"] == developer_id]
    dev_prs    = DATA["prs"][DATA["prs"]["developer_id"] == developer_id]
    dev_bugs   = DATA["bugs"][DATA["bugs"]["developer_id"] == developer_id]

    # --- Lead Time ---
    lead_time = round(dev_deploy["lead_time_days"].mean(), 1) if not dev_deploy.empty else 0

    # --- Cycle Time ---
    cycle_time = round(dev_jira["cycle_time_days"].mean(), 1) if not dev_jira.empty else 0

    # --- Bug Rate ---
    completed_issues = len(dev_jira[dev_jira["status"] == "Done"])
    bug_count = len(dev_bugs)
    bug_rate = round((bug_count / completed_issues * 100), 1) if completed_issues > 0 else 0

    # --- Deployment Frequency (per month) ---
    if not dev_deploy.empty:
        prod_deploys = dev_deploy[dev_deploy["environment"] == "prod"]
        months = prod_deploys["month_deployed"].nunique() if not prod_deploys.empty else 1
        deploy_freq = round(len(prod_deploys) / months, 1)
    else:
        deploy_freq = 0

    # --- PR Throughput (merged PRs per month) ---
    if not dev_prs.empty:
        merged_prs = dev_prs[dev_prs["status"] == "merged"]
        months = merged_prs["month_merged"].nunique() if not merged_prs.empty else 1
        pr_throughput = round(len(merged_prs) / months, 1)
    else:
        pr_throughput = 0

    return {
        "lead_time_days":   lead_time,
        "cycle_time_days":  cycle_time,
        "bug_rate_pct":     bug_rate,
        "deployment_freq":  deploy_freq,
        "pr_throughput":    pr_throughput,
    }


# ---------------------------------------------------------------------------
# 3. INSIGHT ENGINE  (rule-based thresholds)
# ---------------------------------------------------------------------------

def generate_insights(metrics: dict) -> list:
    """
    Returns a list of insight objects — one per metric.
    Each object has: metric, value, status, explanation, suggestions.

    Thresholds are based on typical industry benchmarks for a small team:
      - lead_time  > 3 days  → high
      - cycle_time > 5 days  → high
      - bug_rate   > 20%     → high
      - deploy_freq < 2/mo   → low
      - pr_throughput < 2/mo → low
    """

    insights = []

    # 1. Lead Time for Changes
    lt = metrics["lead_time_days"]
    if lt > 4:
        status = "high"
        explanation = (
            f"Your average lead time is {lt} days — above the healthy threshold of ~3 days. "
            "This often indicates PRs are waiting too long in review before hitting production."
        )
        suggestions = [
            "Keep PRs small (< 300 lines) so reviews are faster and cheaper.",
            "Set a team norm: PR reviews should be completed within 24 hours of opening.",
        ]
    elif lt > 3:
        status = "medium"
        explanation = (
            f"Lead time is {lt} days — slightly elevated. "
            "Minor review delays or deployment pipeline bottlenecks may be causing drift."
        )
        suggestions = [
            "Audit your CI/CD pipeline for slow stages (e.g., long test suites).",
            "Reduce PR scope to enable quicker approvals.",
        ]
    else:
        status = "good"
        explanation = f"Lead time is {lt} days — healthy. Code is shipping to production quickly."
        suggestions = ["Keep PRs focused. Maintain current review discipline."]

    insights.append({"metric": "Lead Time for Changes", "value": f"{lt} days",
                      "status": status, "explanation": explanation, "suggestions": suggestions})

    # 2. Cycle Time
    ct = metrics["cycle_time_days"]
    if ct > 5:
        status = "high"
        explanation = (
            f"Cycle time is {ct} days — stories are taking longer than expected from start to done. "
            "This usually points to task complexity, unclear requirements, or context switching."
        )
        suggestions = [
            "Break large stories (> 5 points) into smaller, independent sub-tasks.",
            "Identify and eliminate blockers early in sprint planning; timebox spikes.",
        ]
    elif ct > 3.5:
        status = "medium"
        explanation = (
            f"Cycle time is {ct} days — slightly above target. "
            "Stories may be slightly oversized or blocked intermittently."
        )
        suggestions = [
            "Add a WIP limit to your board to reduce multitasking.",
            "Review story definition-of-ready criteria in sprint planning.",
        ]
    else:
        status = "good"
        explanation = f"Cycle time is {ct} days — tasks are completing efficiently."
        suggestions = ["Maintain story sizing discipline to keep this green."]

    insights.append({"metric": "Cycle Time", "value": f"{ct} days",
                      "status": status, "explanation": explanation, "suggestions": suggestions})

    # 3. Bug Rate
    br = metrics["bug_rate_pct"]
    if br > 25:
        status = "high"
        explanation = (
            f"Bug rate is {br}% — roughly 1 in 4 tickets you close is generating a defect. "
            "This signals insufficient test coverage or edge-case handling."
        )
        suggestions = [
            "Add unit and integration tests for every new PR before merge.",
            "Run a root-cause review on recent bugs; prioritise fixing test gaps first.",
        ]
    elif br > 10:
        status = "medium"
        explanation = (
            f"Bug rate is {br}% — moderate. Some issues are escaping to production "
            "that could be caught earlier with better test coverage."
        )
        suggestions = [
            "Introduce a pre-merge checklist: edge cases, error handling, null inputs.",
            "Pair with a reviewer specifically for test review, not just logic review.",
        ]
    elif br == 0:
        status = "good"
        explanation = "No bugs reported for your tickets — great quality signal!"
        suggestions = ["Continue writing tests. Zero bugs is the goal, keep it there."]
    else:
        status = "good"
        explanation = f"Bug rate is {br}% — within acceptable range."
        suggestions = ["Monitor for trends. Even low bug rates should be reviewed periodically."]

    insights.append({"metric": "Bug Rate", "value": f"{br}%",
                      "status": status, "explanation": explanation, "suggestions": suggestions})

    # 4. Deployment Frequency
    df = metrics["deployment_freq"]
    if df < 1.5:
        status = "low"
        explanation = (
            f"You're deploying {df} times/month — less than twice. "
            "Infrequent deployments increase risk per release and slow feedback loops."
        )
        suggestions = [
            "Adopt trunk-based development: merge smaller changes more often.",
            "Automate your deployment pipeline to reduce the friction of releasing.",
        ]
    elif df < 2.5:
        status = "medium"
        explanation = (
            f"Deployment frequency is {df}/month — moderate. "
            "There's room to ship more incremental changes rather than batching work."
        )
        suggestions = [
            "Aim for at least 2–3 deployments per month per developer.",
            "Use feature flags to separate deployment from release if needed.",
        ]
    else:
        status = "good"
        explanation = f"Deploying {df} times/month — strong cadence of continuous delivery."
        suggestions = ["Keep deployment batches small to maintain low risk per release."]

    insights.append({"metric": "Deployment Frequency", "value": f"{df}/month",
                      "status": status, "explanation": explanation, "suggestions": suggestions})

    # 5. PR Throughput
    pt = metrics["pr_throughput"]
    if pt < 1.5:
        status = "low"
        explanation = (
            f"PR throughput is {pt} merged PRs/month — below the expected minimum. "
            "Low throughput may mean PRs are too large, stuck in review, or work is blocked."
        )
        suggestions = [
            "Split large features into multiple smaller PRs to increase merge velocity.",
            "Check if any PRs have been open for > 3 days and triage them immediately.",
        ]
    elif pt < 2.5:
        status = "medium"
        explanation = (
            f"PR throughput is {pt}/month — acceptable but could be higher. "
            "There's room to increase development output with leaner PR cycles."
        )
        suggestions = [
            "Review how long PRs sit before first review — target under 4 hours.",
            "Ensure PRs have a clear scope so reviewers can approve without back-and-forth.",
        ]
    else:
        status = "good"
        explanation = f"Merging {pt} PRs/month — strong development output."
        suggestions = ["Maintain PR quality alongside volume. Speed without quality creates bugs."]

    insights.append({"metric": "PR Throughput", "value": f"{pt}/month",
                      "status": status, "explanation": explanation, "suggestions": suggestions})

    return insights


# ---------------------------------------------------------------------------
# 4. API ROUTES
# ---------------------------------------------------------------------------

@app.route("/developers")
def get_developers():
    """Return list of all developers."""
    devs = DATA["developers"][["developer_id", "developer_name", "team_name", "level"]].copy()
    return jsonify(devs.to_dict(orient="records"))


@app.route("/metrics/<developer_id>")
def get_metrics(developer_id):
    """Return computed metrics for a developer."""
    metrics = compute_metrics(developer_id)
    return jsonify({"developer_id": developer_id, "metrics": metrics})


@app.route("/insights/<developer_id>")
def get_insights(developer_id):
    """Return insights + suggestions for a developer."""
    metrics = compute_metrics(developer_id)
    insights = generate_insights(metrics)
    return jsonify({"developer_id": developer_id, "insights": insights})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
