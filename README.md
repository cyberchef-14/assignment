# Dev Pulse — Developer Productivity Dashboard

A focused MVP that reads developer data from Excel and surfaces
5 DORA-style metrics with rule-based insights and action suggestions.

---

## Project Structure

```
dev-dashboard/
├── backend/
│   ├── app.py           ← Flask API (3 endpoints)
│   ├── requirements.txt
│   └── data.xlsx        ← Source data (copy your Excel file here)
└── frontend/
    ├── public/index.html
    ├── package.json
    └── src/
        ├── App.js                       ← Root component, fetches data
        ├── App.css                      ← All styles
        └── components/
            ├── DeveloperSelector.js     ← Dropdown
            ├── MetricsGrid.js           ← 5 metric cards with mini bars
            └── InsightsPanel.js         ← Expandable insight cards
```

---

## Setup

### Backend (Flask)

```bash
cd backend
pip install -r requirements.txt
python app.py
# → Running on http://localhost:5000
```

### Frontend (React)

```bash
cd frontend
npm install
npm start
# → Opens http://localhost:3000
```

---

## API Endpoints

| Method | Route                     | Returns                            |
|--------|---------------------------|------------------------------------|
| GET    | /developers               | List of all developers             |
| GET    | /metrics/<developer_id>   | 5 computed metrics                 |
| GET    | /insights/<developer_id>  | Insight text + suggestions per metric |

---

## Metric Definitions (exact logic)

| Metric               | Formula                                           | Data Source           |
|----------------------|---------------------------------------------------|-----------------------|
| Lead Time for Changes | avg(lead_time_days) per developer                | Fact_CI_Deployments   |
| Cycle Time           | avg(cycle_time_days) per developer               | Fact_Jira_Issues      |
| Bug Rate             | bugs / completed issues × 100                   | Fact_Bug_Reports + Jira |
| Deployment Frequency | prod deployments / distinct months               | Fact_CI_Deployments   |
| PR Throughput        | merged PRs / distinct months                    | Fact_Pull_Requests    |

---

## Insight Engine — Thresholds

```
Lead Time  > 4 days  → high   | 3–4 days → medium | ≤ 3   → good
Cycle Time > 5 days  → high   | 3.5–5   → medium  | ≤ 3.5 → good
Bug Rate   > 25%     → high   | 10–25%  → medium  | ≤ 10  → good
Deploy Freq < 1.5/mo → low    | 1.5–2.5 → medium  | ≥ 2.5 → good
PR Throughput < 1.5/mo → low  | 1.5–2.5 → medium  | ≥ 2.5 → good
```

---

## How to Explain in an Interview

**Q: Walk me through the architecture.**

The system has three layers:
1. **Data layer** — Excel workbook with four tables: developers, Jira issues, PRs, deployments, bugs. Loaded once at startup into pandas DataFrames.
2. **API layer** — Flask exposes three REST endpoints. For each developer, we filter the DataFrames by developer_id and compute aggregates (mean, count, nunique).
3. **UI layer** — React fetches from the API on developer selection, renders metric cards and expandable insight panels.

**Q: How does the insight engine work?**

It's purely rule-based — no ML. We define thresholds for each metric (e.g., lead time > 4 days is "high"). Based on which bucket a value falls into, we return a pre-written explanation and 1–2 suggestions. Simple, transparent, and easy to adjust.

**Q: Why did you compute deployment frequency as deploys per distinct month?**

Because we have data spanning two months (March + April). If we divided by a fixed number like 30, developers with data only in one month would look worse. Dividing by distinct months normalises it fairly.

**Q: How would you scale this beyond an MVP?**

- Replace Excel with a real database (Postgres)
- Add authentication so each developer sees only their own data
- Parameterise thresholds (make them configurable per team/role)
- Add a manager view (team-level aggregates)
- Persist historical snapshots to show trend lines over time
