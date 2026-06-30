# 🛡️ Urban Safety Analytics Dashboard

> **CivicInsight Analytics — Public Safety Data Intelligence Platform**
> _Turning city data into community action._

An interactive, responsive analytics dashboard that turns three raw public-safety
datasets into five clear, decision-ready views — incident hotspots, time-of-day
trends, incident-type breakdown, seasonal patterns, and emergency-response
performance. Built in **Python** with **Streamlit** and **Plotly**.

<p>
  <img alt="Python"    src="https://img.shields.io/badge/Python-3.10%2B-13213C">
  <img alt="Streamlit" src="https://img.shields.io/badge/Streamlit-1.58-2F6BFF">
  <img alt="Plotly"    src="https://img.shields.io/badge/Plotly-6.8-2F9E67">
  <img alt="License"   src="https://img.shields.io/badge/License-MIT-F2B544">
</p>

---

## ✨ Highlights

- **5 interactive views**, each with KPI cards and working slicers (filters)
- **Responsive layout** — adapts cleanly from wide desktop to laptop screens
- **Brand-consistent design** — civic colour palette, severity colour-coding
  (🔴 high / slow · 🟠 medium · 🟢 low / fast)
- **100% self-contained** — all data bundled as CSV; no external APIs, databases,
  or cloud services
- **Reproducible** — calculated fields (Risk Tier, Hour, Month, Quarter,
  growth rate) are built in code from the raw data

---

## 📸 The Five Views

### 1 · Incident Hotspots
Where safety pressure is highest — incident concentration and **High / Medium / Low**
risk tier per area.
![Incident Hotspots](screenshots/UrbanSafety_Screenshot_View1_IncidentHotspots_v1.png)

### 2 · Time-of-Day Trends
When incidents happen — hour-of-day heatmap, peak 3-hour window, day-of-week pattern.
![Time-of-Day Trends](screenshots/UrbanSafety_Screenshot_View2_TimeOfDayTrends_v1.png)

### 3 · Incident Type Breakdown
What kinds of incidents occur — composition and month-over-month trend.
![Incident Type Breakdown](screenshots/UrbanSafety_Screenshot_View3_IncidentTypeBreakdown_v1.png)

### 4 · Seasonal & Monthly Patterns
How incidents change over time — monthly trend and quarterly aggregation.
![Seasonal Patterns](screenshots/UrbanSafety_Screenshot_View4_SeasonalPatterns_v1.png)

### 5 · Emergency Response Performance
How fast emergency services respond — by service type and by area.
![Response Performance](screenshots/UrbanSafety_Screenshot_View5_ResponsePerformance_v1.png)

---

## 🚀 Quick Start

```bash
# 1. Clone the repository
git clone https://github.com/Farhan1232/urban-safety-analytics-dashboard.git
cd urban-safety-analytics-dashboard

# 2. (Recommended) create a virtual environment
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Launch the dashboard
streamlit run dashboard/UrbanSafety_Dashboard_Python_v1.py
```

The app opens automatically at **http://localhost:8501**. Use the **left sidebar**
to switch views and the **slicers** at the top of each view to filter the data —
every chart and KPI updates instantly.

---

## 📊 Datasets

All data lives in [`/data`](data) and is loaded & cleaned in-tool (sources unchanged):

| File | Rows | Description |
|------|------|-------------|
| `UrbanSafety_Incidents_v1.csv` | 1,200 | Incident records — type, area, date, time, severity |
| `UrbanSafety_EmergencyCalls_v1.csv` | 780 | Emergency calls — service category, response time, status |
| `UrbanSafety_AreaDemographics_v1.csv` | 8 | Area context — population, size, stations, hospitals |

**Coverage:** Jan 2025 – Jun 2026 · 8 city areas · linked by `Incident_ID` and `Area`.

---

## 🧮 Calculated Fields

| Field | Definition |
|-------|------------|
| **Hour** | Hour (00–23) extracted from incident time |
| **Month / Quarter** | Derived from incident date for trend & Q1–Q4 aggregation |
| **Growth rate** | Month-over-month % change in incident count |
| **Risk Tier** | Severity-weighted score per area (High=3, Medium=2, Low=1), ranked → top 3 = High, next 3 = Medium, bottom 2 = Low |
| **Incidents per 1,000 pop** | Incident count normalised by area population |

---

## 📁 Project Structure

```
urban-safety-analytics-dashboard/
├── dashboard/                          # Application source code
│   ├── UrbanSafety_Dashboard_Python_v1.py   # Main Streamlit app (5 views)
│   ├── UrbanSafety_Core_v1.py               # Data loading, cleaning, calculated fields
│   └── UrbanSafety_Charts_v1.py             # Shared, brand-styled Plotly charts
├── data/                               # Three bundled source datasets (CSV)
├── screenshots/                        # Five 1920×1080 view exports
├── report/                             # Insight summary report (PDF)
├── requirements.txt
├── LICENSE
└── README.md
```

---

## 🔍 Key Findings (from the bundled data)

- **Downtown** is the top hotspot (235 incidents); the three High-risk areas account for ~48% of all incidents.
- Incidents peak in the **late evening (21:00–23:59)**; **Sunday** is the busiest day.
- **Theft** is the most common incident type (~30%).
- Average emergency response is **10.3 minutes**; **Fire** is the slowest service (~15 min), and the **low-incident outer areas wait longest** — response resourcing tracks the urban core.

Full analysis: [`report/UrbanSafety_InsightReport_v1.pdf`](report/UrbanSafety_InsightReport_v1.pdf).

---

## 🛠️ Built With

**Python · pandas · Plotly · Streamlit**

## 📄 License

Released under the [MIT License](LICENSE).
